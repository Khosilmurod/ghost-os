#!/usr/bin/env python3
"""
Configuration for AI OS Agent with AskUI interface
"""

import os
from typing import Dict, Any

# OS Agent Configuration
OS_AGENT_CONFIG = {
    # Screenshot settings
    "screenshot_dir": "/tmp/ai_os_screenshots",
    "screenshot_format": "png",
    "screenshot_delay": 0.5,
    
    # Automation settings
    "action_delay": 0.3,  # Delay between individual actions
    "command_timeout": 30,  # Max time for command execution
    "app_launch_timeout": 10,  # Max time to wait for app launch
    
    # Vision/OCR settings
    "ocr_confidence": 60,
    "screenshot_analysis": True,
    "debug_mode": True,
    
    # Task execution
    "max_retry_attempts": 3,
    "step_verification": True,
    "auto_screenshot": True,
    
    # Logging
    "log_level": "INFO",
    "log_file": "/tmp/ai_os_agent.log",
    "verbose_output": True
}

# App-specific configurations
APP_CONFIGS = {
    "calculator": {
        "bundle_id": "com.apple.calculator",
        "launch_command": "Calculator",
        "window_title": "Calculator"
    },
    "safari": {
        "bundle_id": "com.apple.Safari", 
        "launch_command": "Safari",
        "window_title": "Safari"
    },
    "chrome": {
        "bundle_id": "com.google.Chrome",
        "launch_command": "Google Chrome", 
        "window_title": "Google Chrome"
    },
    "finder": {
        "bundle_id": "com.apple.finder",
        "launch_command": "Finder",
        "window_title": "Finder"
    },
    "calendar": {
        "bundle_id": "com.apple.iCal",
        "launch_command": "Calendar",
        "window_title": "Calendar"
    },
    "mail": {
        "bundle_id": "com.apple.mail", 
        "launch_command": "Mail",
        "window_title": "Mail"
    },
    "notes": {
        "bundle_id": "com.apple.Notes",
        "launch_command": "Notes", 
        "window_title": "Notes"
    },
    "terminal": {
        "bundle_id": "com.apple.Terminal",
        "launch_command": "Terminal",
        "window_title": "Terminal"
    }
}

# Natural language command patterns
COMMAND_PATTERNS = {
    "open_app": [
        "open {app}",
        "launch {app}",
        "start {app}",
        "run {app}"
    ],
    "type_text": [
        "type {text}",
        "enter {text}",
        "input {text}",
        "write {text}"
    ],
    "press_key": [
        "press {key}",
        "hit {key}",
        "push {key}",
        "tap {key}"
    ],
    "wait": [
        "wait {seconds}",
        "pause {seconds}",
        "sleep {seconds}",
        "delay {seconds}"
    ],
    "screenshot": [
        "take screenshot",
        "capture screen",
        "screenshot",
        "capture"
    ]
}

# Common key mappings
KEY_MAPPINGS = {
    "enter": "return",
    "return": "return",
    "space": "space", 
    "tab": "tab",
    "escape": "escape",
    "esc": "escape",
    "delete": "delete",
    "backspace": "delete",
    "cmd": "command",
    "command": "command",
    "ctrl": "control",
    "control": "control",
    "opt": "option",
    "option": "option",
    "alt": "option",
    "shift": "shift",
    "up": "up arrow",
    "down": "down arrow", 
    "left": "left arrow",
    "right": "right arrow",
    "f1": "f1", "f2": "f2", "f3": "f3", "f4": "f4",
    "f5": "f5", "f6": "f6", "f7": "f7", "f8": "f8",
    "f9": "f9", "f10": "f10", "f11": "f11", "f12": "f12"
}

def get_config() -> Dict[str, Any]:
    """Get complete configuration"""
    return {
        "os_agent": OS_AGENT_CONFIG,
        "apps": APP_CONFIGS,
        "patterns": COMMAND_PATTERNS,
        "keys": KEY_MAPPINGS
    }

def setup_directories():
    """Create necessary directories"""
    screenshot_dir = OS_AGENT_CONFIG["screenshot_dir"]
    if not os.path.exists(screenshot_dir):
        os.makedirs(screenshot_dir, exist_ok=True)
        print(f"Created screenshot directory: {screenshot_dir}")
    
    return True

def validate_environment():
    """Validate environment setup"""
    issues = []
    
    # Check macOS
    if os.uname().sysname != "Darwin":
        issues.append("This agent is designed for macOS only")
    
    # Check required directories
    screenshot_dir = OS_AGENT_CONFIG["screenshot_dir"]
    if not os.path.exists(screenshot_dir):
        try:
            os.makedirs(screenshot_dir, exist_ok=True)
        except:
            issues.append(f"Cannot create screenshot directory: {screenshot_dir}")
    
    # Check screencapture command
    if os.system("which screencapture > /dev/null 2>&1") != 0:
        issues.append("screencapture command not available")
    
    # Check osascript (AppleScript)
    if os.system("which osascript > /dev/null 2>&1") != 0:
        issues.append("osascript (AppleScript) not available")
    
    return issues

if __name__ == "__main__":
    print("AI OS Agent Configuration")
    print("=" * 30)
    
    # Validate environment
    issues = validate_environment()
    if issues:
        print("❌ Environment Issues:")
        for issue in issues:
            print(f"  - {issue}")
    else:
        print("✅ Environment validation passed")
    
    # Setup directories
    setup_directories()
    
    # Show config summary
    config = get_config()
    print(f"\n📋 Configuration Summary:")
    print(f"  Screenshot dir: {config['os_agent']['screenshot_dir']}")
    print(f"  Debug mode: {config['os_agent']['debug_mode']}")
    print(f"  Supported apps: {len(config['apps'])}")
    print(f"  Command patterns: {len(config['patterns'])}")
    print(f"  Key mappings: {len(config['keys'])}")
