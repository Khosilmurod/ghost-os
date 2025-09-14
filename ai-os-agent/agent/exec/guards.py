"""Safety guards and validation for action plans."""

import os
import yaml
from pathlib import Path
from typing import Set, List, Optional
from ..planner.plan_schema import Plan, Action, ValidationResult
import logging

logger = logging.getLogger(__name__)


class SafetyGuards:
    """Validates plans against security policies."""
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize with allowlist configuration."""
        if config_path is None:
            # Default to config in project root
            project_root = Path(__file__).parent.parent.parent
            self.config_path = project_root / "config" / "allowlists.yaml"
        else:
            self.config_path = Path(config_path)
        self._load_config()
    
    def _load_config(self):
        """Load allowlist configuration from YAML."""
        try:
            with open(self.config_path, 'r') as f:
                config = yaml.safe_load(f)
                
            self.allowed_apps: Set[str] = set(config.get('apps', {}).get('allowed', []))
            self.allowed_path_roots: List[str] = config.get('paths', {}).get('roots', [])
            self.denied_paths: List[str] = config.get('paths', {}).get('denied', [])
            self.denied_keys: Set[str] = set(config.get('keys', {}).get('denied', []))
            self.max_steps: int = config.get('limits', {}).get('max_steps', 15)
            self.min_wait_ms: int = config.get('limits', {}).get('min_wait_ms', 150)
            
            # Expand home directory paths
            self.allowed_path_roots = [os.path.expanduser(path) for path in self.allowed_path_roots]
            self.denied_paths = [os.path.expanduser(path) for path in self.denied_paths]
            
            logger.info(f"Loaded security config: {len(self.allowed_apps)} apps, {len(self.allowed_path_roots)} path roots")
            
        except Exception as e:
            logger.error(f"Failed to load security config: {e}")
            # Fallback to minimal safe defaults
            self._load_defaults()
    
    def _load_defaults(self):
        """Load minimal safe defaults if config fails."""
        self.allowed_apps = {"Google Chrome", "Finder", "Preview", "TextEdit"}
        self.allowed_path_roots = [
            os.path.expanduser("~/Downloads"),
            os.path.expanduser("~/Desktop/agent-demo"),
            os.path.expanduser("~/Documents/agent-demo")
        ]
        self.denied_paths = [
            os.path.expanduser("~/Library"),
            "/System", "/usr", "/bin", "/sbin"
        ]
        self.denied_keys = {"CMD+Q", "CMD+ALT+ESC", "CMD+SHIFT+DELETE"}
        self.max_steps = 15
        self.min_wait_ms = 150
    
    def validate_plan(self, plan: Plan) -> ValidationResult:
        """
        Validate a complete plan against security policies.
        
        Args:
            plan: The plan to validate
            
        Returns:
            ValidationResult with errors/warnings
        """
        result = ValidationResult(valid=True)
        
        # Check step count
        if len(plan.steps) > self.max_steps:
            result.add_error(f"Plan exceeds maximum steps: {len(plan.steps)} > {self.max_steps}")
        
        # Validate each step
        for i, step in enumerate(plan.steps):
            step_result = self.validate_action(step)
            if not step_result.valid:
                for error in step_result.errors:
                    result.add_error(f"Step {i+1}: {error}")
            for warning in step_result.warnings:
                result.add_warning(f"Step {i+1}: {warning}")
        
        # Plan-level checks
        self._validate_plan_patterns(plan, result)
        
        return result
    
    def validate_action(self, action: Action) -> ValidationResult:
        """
        Validate a single action.
        
        Args:
            action: The action to validate
            
        Returns:
            ValidationResult
        """
        result = ValidationResult(valid=True)
        
        if action.action in ["open_app", "focus_app"]:
            self._validate_app_action(action, result)
        elif action.action in ["rename_file", "move_file"]:
            self._validate_file_action(action, result)
        elif action.action == "key":
            self._validate_key_action(action, result)
        elif action.action == "open_url":
            self._validate_url_action(action, result)
        elif action.action == "type_text":
            self._validate_text_action(action, result)
        
        return result
    
    def _validate_app_action(self, action: Action, result: ValidationResult):
        """Validate app open/focus actions."""
        if not action.app_name:
            result.add_error("App name is required")
            return
            
        if action.app_name not in self.allowed_apps:
            result.add_error(f"App not allowed: {action.app_name}")
            result.add_warning(f"Allowed apps: {', '.join(sorted(self.allowed_apps))}")
    
    def _validate_file_action(self, action: Action, result: ValidationResult):
        """Validate file rename/move actions."""
        if not action.source_path:
            result.add_error("Source path is required")
            return
            
        if not action.target_path:
            result.add_error("Target path is required")
            return
        
        # Expand paths
        source_path = os.path.expanduser(action.source_path)
        target_path = os.path.expanduser(action.target_path)
        
        # Check source path is allowed
        if not self._is_path_allowed(source_path):
            result.add_error(f"Source path not allowed: {source_path}")
        
        # Check target path is allowed
        if not self._is_path_allowed(target_path):
            result.add_error(f"Target path not allowed: {target_path}")
        
        # Check for denied paths
        if self._is_path_denied(source_path):
            result.add_error(f"Source path is forbidden: {source_path}")
            
        if self._is_path_denied(target_path):
            result.add_error(f"Target path is forbidden: {target_path}")
    
    def _validate_key_action(self, action: Action, result: ValidationResult):
        """Validate key combination actions."""
        if not action.key_combo:
            result.add_error("Key combo is required")
            return
            
        if action.key_combo in self.denied_keys:
            result.add_error(f"Dangerous key combo not allowed: {action.key_combo}")
    
    def _validate_url_action(self, action: Action, result: ValidationResult):
        """Validate URL navigation actions."""
        if not action.url:
            result.add_error("URL is required")
            return
        
        # Basic URL validation
        if not (action.url.startswith('http://') or action.url.startswith('https://')):
            result.add_warning(f"URL should start with http:// or https://: {action.url}")
        
        # Check for suspicious URLs
        suspicious_patterns = ['localhost', '127.0.0.1', 'file://', 'javascript:']
        for pattern in suspicious_patterns:
            if pattern in action.url.lower():
                result.add_warning(f"Potentially unsafe URL pattern: {pattern}")
    
    def _validate_text_action(self, action: Action, result: ValidationResult):
        """Validate text typing actions."""
        if not action.text:
            result.add_error("Text is required")
            return
        
        # Check for suspicious text patterns
        if len(action.text) > 1000:
            result.add_warning("Very long text input - may be suspicious")
        
        # Check for shell command patterns
        shell_patterns = ['rm -rf', 'sudo', '$(', '`', '&&', '||', ';']
        for pattern in shell_patterns:
            if pattern in action.text:
                result.add_warning(f"Text contains shell command pattern: {pattern}")
    
    def _validate_plan_patterns(self, plan: Plan, result: ValidationResult):
        """Validate plan-level patterns and sequences."""
        # Check for too many file operations
        file_ops = sum(1 for step in plan.steps if step.action in ['rename_file', 'move_file'])
        if file_ops > 5:
            result.add_warning(f"Many file operations ({file_ops}) - verify intent")
        
        # Check for suspicious app switching
        app_switches = sum(1 for step in plan.steps if step.action in ['open_app', 'focus_app'])
        if app_switches > 3:
            result.add_warning(f"Frequent app switching ({app_switches}) - may be inefficient")
    
    def _is_path_allowed(self, path: str) -> bool:
        """Check if a path is under allowed root directories."""
        abs_path = os.path.abspath(os.path.expanduser(path))
        
        for root in self.allowed_path_roots:
            abs_root = os.path.abspath(root)
            if abs_path.startswith(abs_root):
                return True
        
        return False
    
    def _is_path_denied(self, path: str) -> bool:
        """Check if a path is explicitly denied."""
        abs_path = os.path.abspath(os.path.expanduser(path))
        
        for denied in self.denied_paths:
            abs_denied = os.path.abspath(denied)
            if abs_path.startswith(abs_denied):
                return True
        
        return False
    
    def get_allowed_apps(self) -> Set[str]:
        """Get set of allowed applications."""
        return self.allowed_apps.copy()
    
    def get_allowed_paths(self) -> List[str]:
        """Get list of allowed path roots."""
        return self.allowed_path_roots.copy()
    
    def get_sandbox_info(self) -> dict:
        """Get sandbox configuration for display."""
        return {
            "allowed_apps": sorted(self.allowed_apps),
            "allowed_paths": self.allowed_path_roots,
            "denied_paths": self.denied_paths,
            "max_steps": self.max_steps,
            "denied_keys": sorted(self.denied_keys)
        }
