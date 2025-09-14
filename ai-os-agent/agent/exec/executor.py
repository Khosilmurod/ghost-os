"""Plan execution engine with dry-run and apply modes."""

import time
import logging
from typing import Tuple, List, Dict, Any, Optional
from ..planner.plan_schema import Plan, Action
from ..state import store
from .guards import SafetyGuards
from . import apps, files, keys, typing, chrome, visual

logger = logging.getLogger(__name__)


class ExecutionResult:
    """Result of executing a plan or action."""
    
    def __init__(self):
        self.success = True
        self.messages: List[str] = []
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.step_results: List[Dict[str, Any]] = []
        
    def add_step_result(self, step_num: int, action: Action, success: bool, message: str, undo_info: Optional[Dict] = None):
        """Add result for a step."""
        self.step_results.append({
            "step": step_num,
            "action": action.action,
            "success": success,
            "message": message,
            "undo_info": undo_info
        })
        
        if success:
            self.messages.append(f"Step {step_num}: {message}")
        else:
            self.errors.append(f"Step {step_num}: {message}")
            self.success = False
    
    def add_error(self, message: str):
        """Add a general error."""
        self.errors.append(message)
        self.success = False
        
    def add_warning(self, message: str):
        """Add a warning."""
        self.warnings.append(message)
    
    def get_summary(self) -> str:
        """Get execution summary."""
        total_steps = len(self.step_results)
        successful_steps = sum(1 for r in self.step_results if r["success"])
        
        if self.success:
            return f"✅ Executed {successful_steps}/{total_steps} steps successfully"
        else:
            return f"❌ Executed {successful_steps}/{total_steps} steps, {total_steps - successful_steps} failed"


class Executor:
    """Executes action plans safely."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize executor with configuration."""
        self.config = config or {}
        self.step_delay_ms = self.config.get("step_delay_ms", 250)
        self.max_retries = self.config.get("max_retries", 2)
        self.guards = SafetyGuards()
        
        # Action dispatch map
        self.action_map = {
            "open_app": self._execute_open_app,
            "focus_app": self._execute_focus_app,
            "new_tab": self._execute_new_tab,
            "open_url": self._execute_open_url,
            "type_text": self._execute_type_text,
            "key": self._execute_key,
            "rename_file": self._execute_rename_file,
            "move_file": self._execute_move_file,
            "wait": self._execute_wait,
            # Visual actions
            "take_screenshot": self._execute_take_screenshot,
            "find_text": self._execute_find_text,
            "click_text": self._execute_click_text,
            "find_image": self._execute_find_image,
            "click_image": self._execute_click_image,
            "wait_for_text": self._execute_wait_for_text,
            "move_mouse": self._execute_move_mouse,
            "click_at": self._execute_click_at
        }
        
        logger.info(f"Initialized executor with {len(self.action_map)} action types")
    
    def execute_plan(self, plan: Plan, mode: str = "dry") -> ExecutionResult:
        """
        Execute a complete plan.
        
        Args:
            plan: The plan to execute
            mode: "dry" for dry-run, "apply" for actual execution
            
        Returns:
            ExecutionResult with details of execution
        """
        result = ExecutionResult()
        
        try:
            # Validate plan first
            validation = self.guards.validate_plan(plan)
            if not validation.valid:
                for error in validation.errors:
                    result.add_error(f"Validation error: {error}")
                return result
            
            # Add warnings
            for warning in validation.warnings:
                result.add_warning(f"Validation warning: {warning}")
            
            logger.info(f"Executing plan: {plan.get_summary()} (mode: {mode})")
            
            if mode == "dry":
                return self._dry_run_plan(plan)
            elif mode == "apply":
                return self._apply_plan(plan)
            else:
                result.add_error(f"Unknown execution mode: {mode}")
                return result
                
        except Exception as e:
            logger.error(f"Error executing plan: {e}")
            result.add_error(f"Execution error: {str(e)}")
            return result
    
    def _dry_run_plan(self, plan: Plan) -> ExecutionResult:
        """Perform a dry run of the plan (no actual actions)."""
        result = ExecutionResult()
        
        result.add_warning("🔍 DRY RUN MODE - No actions will be performed")
        
        for i, step in enumerate(plan.steps, 1):
            description = step.get_description()
            result.add_step_result(i, step, True, f"Would execute: {description}")
            
            # Simulate timing
            if self.step_delay_ms > 0:
                time.sleep(self.step_delay_ms / 1000.0)
        
        logger.info(f"Dry run completed: {len(plan.steps)} steps simulated")
        return result
    
    def _apply_plan(self, plan: Plan) -> ExecutionResult:
        """Apply the plan with actual actions."""
        result = ExecutionResult()
        
        result.add_warning("⚡ APPLY MODE - Executing real actions")
        
        # Increment session count
        store.get_state_store().increment_session_count()
        
        for i, step in enumerate(plan.steps, 1):
            try:
                success, message, undo_info = self._execute_action(step)
                result.add_step_result(i, step, success, message, undo_info)
                
                # Log undo info if available
                if undo_info:
                    store.append_undo(undo_info)
                
                # Update state based on action
                self._update_state(step, success)
                
                # If step failed and we have max retries, maybe retry
                if not success and self.max_retries > 0:
                    logger.warning(f"Step {i} failed, but continuing with next step")
                
                # Pace the execution
                if i < len(plan.steps) and self.step_delay_ms > 0:
                    time.sleep(self.step_delay_ms / 1000.0)
                    
            except Exception as e:
                logger.error(f"Error executing step {i}: {e}")
                result.add_step_result(i, step, False, f"Error: {str(e)}")
        
        logger.info(f"Applied plan: {result.get_summary()}")
        return result
    
    def _execute_action(self, action: Action) -> Tuple[bool, str, Dict]:
        """Execute a single action."""
        action_type = action.action
        
        if action_type not in self.action_map:
            return False, f"Unknown action type: {action_type}", {}
        
        try:
            handler = self.action_map[action_type]
            return handler(action)
        except Exception as e:
            logger.error(f"Error in action {action_type}: {e}")
            return False, f"Action error: {str(e)}", {}
    
    def _execute_open_app(self, action: Action) -> Tuple[bool, str, Dict]:
        """Execute open_app action."""
        if not action.app_name:
            return False, "App name is required", {}
        return apps.open_app(action.app_name) + ({},)
    
    def _execute_focus_app(self, action: Action) -> Tuple[bool, str, Dict]:
        """Execute focus_app action."""
        if not action.app_name:
            return False, "App name is required", {}
        return apps.focus_app(action.app_name) + ({},)
    
    def _execute_new_tab(self, action: Action) -> Tuple[bool, str, Dict]:
        """Execute new_tab action."""
        return chrome.new_tab() + ({},)
    
    def _execute_open_url(self, action: Action) -> Tuple[bool, str, Dict]:
        """Execute open_url action."""
        if not action.url:
            return False, "URL is required", {}
        return chrome.open_url(action.url) + ({},)
    
    def _execute_type_text(self, action: Action) -> Tuple[bool, str, Dict]:
        """Execute type_text action."""
        if not action.text:
            return False, "Text is required", {}
        return typing.type_text(action.text) + ({},)
    
    def _execute_key(self, action: Action) -> Tuple[bool, str, Dict]:
        """Execute key action."""
        if not action.key_combo:
            return False, "Key combination is required", {}
        return keys.send_key_combo(action.key_combo) + ({},)
    
    def _execute_rename_file(self, action: Action) -> Tuple[bool, str, Dict]:
        """Execute rename_file action."""
        if not action.source_path or not action.target_path:
            return False, "Source and target paths are required", {}
            
        # Handle "newest.pdf" pattern
        source_path = action.source_path
        if source_path and "newest.pdf" in source_path:
            actual_newest = files.newest_pdf_in_downloads()
            if actual_newest:
                source_path = actual_newest
            else:
                return False, "No PDF files found in Downloads", {}
        
        success, message, undo_info = files.rename_file(source_path, action.target_path)
        return success, message, undo_info or {}
    
    def _execute_move_file(self, action: Action) -> Tuple[bool, str, Dict]:
        """Execute move_file action."""
        if not action.source_path or not action.target_path:
            return False, "Source and target paths are required", {}
            
        # Handle patterns in source path
        source_path = action.source_path
        if source_path and "newest.pdf" in source_path:
            actual_newest = files.newest_pdf_in_downloads()
            if actual_newest:
                source_path = actual_newest
            else:
                return False, "No PDF files found in Downloads", {}
        
        success, message, undo_info = files.move_file(source_path, action.target_path)
        return success, message, undo_info or {}
    
    def _execute_wait(self, action: Action) -> Tuple[bool, str, Dict]:
        """Execute wait action."""
        if not action.duration:
            return False, "Duration is required", {}
            
        duration_str = action.duration
        
        try:
            # Parse duration (e.g., "2s", "500ms")
            if duration_str.endswith("ms"):
                duration_ms = int(duration_str[:-2])
            elif duration_str.endswith("s"):
                duration_ms = int(float(duration_str[:-1]) * 1000)
            else:
                # Assume seconds
                duration_ms = int(float(duration_str) * 1000)
            
            time.sleep(duration_ms / 1000.0)
            return True, f"Waited {duration_str}", {}
            
        except ValueError:
            return False, f"Invalid duration format: {duration_str}", {}
    
    def _execute_take_screenshot(self, action: Action) -> Tuple[bool, str, Dict]:
        """Execute take_screenshot action."""
        try:
            screenshot_path = action.screenshot_path
            if not screenshot_path:
                # Default path
                import time
                screenshot_path = f"/Users/khosilmurod/Desktop/screenshot_{int(time.time())}.png"
            
            result = visual.take_screenshot(screenshot_path)
            if result:
                return True, f"Screenshot saved to {screenshot_path}", {}
            else:
                return False, "Failed to take screenshot", {}
        except Exception as e:
            return False, f"Screenshot error: {str(e)}", {}
    
    def _execute_find_text(self, action: Action) -> Tuple[bool, str, Dict]:
        """Execute find_text action."""
        if not action.text:
            return False, "Text is required for find_text action", {}
        
        try:
            confidence = action.confidence or 0.7
            coords = visual.find_text_on_screen(action.text, confidence)
            if coords:
                return True, f"Found text '{action.text}' at {coords}", {}
            else:
                return False, f"Text '{action.text}' not found on screen", {}
        except Exception as e:
            return False, f"Find text error: {str(e)}", {}
    
    def _execute_click_text(self, action: Action) -> Tuple[bool, str, Dict]:
        """Execute click_text action."""
        if not action.text:
            return False, "Text is required for click_text action", {}
        
        try:
            confidence = action.confidence or 0.7
            success = visual.click_on_text(action.text, confidence)
            if success:
                return True, f"Clicked on text '{action.text}'", {}
            else:
                return False, f"Could not click on text '{action.text}' - not found", {}
        except Exception as e:
            return False, f"Click text error: {str(e)}", {}
    
    def _execute_find_image(self, action: Action) -> Tuple[bool, str, Dict]:
        """Execute find_image action."""
        if not action.image_path:
            return False, "Image path is required for find_image action", {}
        
        try:
            confidence = action.confidence or 0.8
            coords = visual.find_image_on_screen(action.image_path, confidence)
            if coords:
                return True, f"Found image at {coords}", {}
            else:
                return False, f"Image not found on screen", {}
        except Exception as e:
            return False, f"Find image error: {str(e)}", {}
    
    def _execute_click_image(self, action: Action) -> Tuple[bool, str, Dict]:
        """Execute click_image action."""
        if not action.image_path:
            return False, "Image path is required for click_image action", {}
        
        try:
            confidence = action.confidence or 0.8
            success = visual.click_on_image(action.image_path, confidence)
            if success:
                return True, f"Clicked on image", {}
            else:
                return False, f"Could not click on image - not found", {}
        except Exception as e:
            return False, f"Click image error: {str(e)}", {}
    
    def _execute_wait_for_text(self, action: Action) -> Tuple[bool, str, Dict]:
        """Execute wait_for_text action."""
        if not action.text:
            return False, "Text is required for wait_for_text action", {}
        
        try:
            timeout = action.timeout or 10.0
            confidence = action.confidence or 0.7
            success = visual.wait_for_text(action.text, timeout, confidence)
            if success:
                return True, f"Text '{action.text}' appeared", {}
            else:
                return False, f"Text '{action.text}' did not appear within {timeout}s", {}
        except Exception as e:
            return False, f"Wait for text error: {str(e)}", {}
    
    def _execute_move_mouse(self, action: Action) -> Tuple[bool, str, Dict]:
        """Execute move_mouse action."""
        if action.x is None or action.y is None:
            return False, "Coordinates (x, y) are required for move_mouse action", {}
        
        try:
            success = visual.move_mouse(action.x, action.y)
            if success:
                return True, f"Moved mouse to ({action.x}, {action.y})", {}
            else:
                return False, "Failed to move mouse", {}
        except Exception as e:
            return False, f"Move mouse error: {str(e)}", {}
    
    def _execute_click_at(self, action: Action) -> Tuple[bool, str, Dict]:
        """Execute click_at action."""
        if action.x is None or action.y is None:
            return False, "Coordinates (x, y) are required for click_at action", {}
        
        try:
            button = action.button or "left"
            success = visual.click_at(action.x, action.y, button)
            if success:
                return True, f"Clicked {button} button at ({action.x}, {action.y})", {}
            else:
                return False, f"Failed to click at ({action.x}, {action.y})", {}
        except Exception as e:
            return False, f"Click at error: {str(e)}", {}
    
    def _update_state(self, action: Action, success: bool):
        """Update persistent state based on action."""
        if not success:
            return
        
        state_store = store.get_state_store()
        
        if action.action in ["open_app", "focus_app"] and action.app_name:
            state_store.set_last_app(action.app_name)
        elif action.action == "open_url" and action.url:
            state_store.set_last_url(action.url)
        elif action.action in ["rename_file", "move_file"]:
            if action.target_path:
                if action.action == "rename_file":
                    state_store.set_last_file(action.target_path)
                else:  # move_file
                    import os
                    filename = os.path.basename(action.source_path or "")
                    target_file = os.path.join(action.target_path, filename)
                    state_store.set_last_file(target_file)
                    state_store.set_last_directory(action.target_path)


def execute_plan(plan: Plan, mode: str = "dry", config: Optional[Dict[str, Any]] = None) -> ExecutionResult:
    """
    Convenience function to execute a plan.
    
    Args:
        plan: Plan to execute
        mode: Execution mode ("dry" or "apply")
        config: Optional configuration
        
    Returns:
        ExecutionResult
    """
    executor = Executor(config)
    return executor.execute_plan(plan, mode)
