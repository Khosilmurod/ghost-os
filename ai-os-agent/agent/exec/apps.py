"""Application control using AppleScript."""

import logging
from typing import Tuple
from ..utils.shell import run_applescript, get_applescript_template

logger = logging.getLogger(__name__)


def open_app(app_name: str) -> Tuple[bool, str]:
    """
    Open/launch an application.
    
    Args:
        app_name: Name of the application to open
        
    Returns:
        Tuple of (success, message)
    """
    try:
        script = get_applescript_template("open_app", app_name=app_name)
        logger.debug(f"AppleScript for {app_name}: {script}")
        success, stdout, stderr = run_applescript(script)
        
        if success:
            logger.info(f"Successfully opened app: {app_name}")
            # Add a small delay to ensure app launches
            import time
            time.sleep(0.5)
            return True, f"Opened {app_name}"
        else:
            logger.error(f"Failed to open app {app_name}: {stderr}")
            return False, f"Failed to open {app_name}: {stderr}"
            
    except Exception as e:
        logger.error(f"Error opening app {app_name}: {e}")
        return False, f"Error opening {app_name}: {str(e)}"


def focus_app(app_name: str) -> Tuple[bool, str]:
    """
    Bring an application to the foreground.
    
    Args:
        app_name: Name of the application to focus
        
    Returns:
        Tuple of (success, message)  
    """
    try:
        script = get_applescript_template("focus_app", app_name=app_name)
        success, stdout, stderr = run_applescript(script)
        
        if success:
            logger.info(f"Successfully focused app: {app_name}")
            return True, f"Focused {app_name}"
        else:
            logger.error(f"Failed to focus app {app_name}: {stderr}")
            return False, f"Failed to focus {app_name}: {stderr}"
            
    except Exception as e:
        logger.error(f"Error focusing app {app_name}: {e}")
        return False, f"Error focusing {app_name}: {str(e)}"


def get_frontmost_app() -> Tuple[bool, str]:
    """
    Get the name of the currently frontmost application.
    
    Returns:
        Tuple of (success, app_name or error_message)
    """
    try:
        script = get_applescript_template("get_frontmost_app")
        success, stdout, stderr = run_applescript(script)
        
        if success and stdout:
            app_name = stdout.strip()
            logger.debug(f"Frontmost app: {app_name}")
            return True, app_name
        else:
            logger.error(f"Failed to get frontmost app: {stderr}")
            return False, f"Failed to get frontmost app: {stderr}"
            
    except Exception as e:
        logger.error(f"Error getting frontmost app: {e}")
        return False, f"Error getting frontmost app: {str(e)}"


def is_app_running(app_name: str) -> Tuple[bool, bool]:
    """
    Check if an application is currently running.
    
    Args:
        app_name: Name of the application to check
        
    Returns:
        Tuple of (success, is_running)
    """
    try:
        script = f'''
            tell application "System Events"
                return (name of processes) contains "{app_name}"
            end tell
        '''
        
        success, stdout, stderr = run_applescript(script)
        
        if success:
            is_running = stdout.strip().lower() == "true"
            logger.debug(f"App {app_name} running: {is_running}")
            return True, is_running
        else:
            logger.error(f"Failed to check if {app_name} is running: {stderr}")
            return False, False
            
    except Exception as e:
        logger.error(f"Error checking if {app_name} is running: {e}")
        return False, False


def quit_app(app_name: str) -> Tuple[bool, str]:
    """
    Quit an application gracefully.
    Note: This is intentionally not exposed in the main action vocabulary for safety.
    
    Args:
        app_name: Name of the application to quit
        
    Returns:
        Tuple of (success, message)
    """
    try:
        script = f'tell application "{app_name}" to quit'
        success, stdout, stderr = run_applescript(script)
        
        if success:
            logger.info(f"Successfully quit app: {app_name}")
            return True, f"Quit {app_name}"
        else:
            logger.error(f"Failed to quit app {app_name}: {stderr}")
            return False, f"Failed to quit {app_name}: {stderr}"
            
    except Exception as e:
        logger.error(f"Error quitting app {app_name}: {e}")
        return False, f"Error quitting {app_name}: {str(e)}"


# Common application names for reference
COMMON_APPS = {
    "chrome": "Google Chrome",
    "safari": "Safari", 
    "finder": "Finder",
    "preview": "Preview",
    "textedit": "TextEdit",
    "terminal": "Terminal",
    "vscode": "Visual Studio Code",
    "xcode": "Xcode"
}


def normalize_app_name(app_name: str) -> str:
    """
    Normalize an application name to its proper form.
    
    Args:
        app_name: Application name (possibly informal)
        
    Returns:
        Normalized application name
    """
    # Convert to lowercase for lookup
    lookup_name = app_name.lower().strip()
    
    # Check common app mappings
    if lookup_name in COMMON_APPS:
        return COMMON_APPS[lookup_name]
    
    # Handle partial matches
    for key, value in COMMON_APPS.items():
        if lookup_name in key or key in lookup_name:
            return value
    
    # Return original if no mapping found (title case)
    return app_name.title()
