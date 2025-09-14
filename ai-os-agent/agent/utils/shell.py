"""Shell utilities for running AppleScript and system commands."""

import subprocess
import logging
from typing import Tuple, Optional
import shlex

logger = logging.getLogger(__name__)


def run_applescript(script: str, timeout: int = 10) -> Tuple[bool, str, str]:
    """
    Run an AppleScript and return success status, stdout, stderr.
    
    Args:
        script: AppleScript code to execute
        timeout: Timeout in seconds
        
    Returns:
        Tuple of (success, stdout, stderr)
    """
    try:
        # Clean up the script - remove extra whitespace and ensure proper formatting
        script = script.strip()
        
        logger.debug(f"Running AppleScript: {script[:100]}...")
        
        result = subprocess.run(
            ['osascript', '-e', script],
            capture_output=True,
            text=True,
            timeout=timeout
        )
        
        success = result.returncode == 0
        stdout = result.stdout.strip()
        stderr = result.stderr.strip()
        
        if not success:
            logger.warning(f"AppleScript failed (code {result.returncode}): {stderr}")
        else:
            logger.debug(f"AppleScript succeeded: {stdout}")
            
        return success, stdout, stderr
        
    except subprocess.TimeoutExpired:
        logger.error(f"AppleScript timed out after {timeout}s")
        return False, "", f"Script timed out after {timeout}s"
    except Exception as e:
        logger.error(f"AppleScript error: {e}")
        return False, "", str(e)


def run_command(cmd: list[str], timeout: int = 10, cwd: Optional[str] = None) -> Tuple[bool, str, str]:
    """
    Run a shell command and return success status, stdout, stderr.
    
    Args:
        cmd: Command as list of strings
        timeout: Timeout in seconds  
        cwd: Working directory
        
    Returns:
        Tuple of (success, stdout, stderr)
    """
    try:
        logger.debug(f"Running command: {' '.join(cmd)}")
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=cwd
        )
        
        success = result.returncode == 0
        stdout = result.stdout.strip()
        stderr = result.stderr.strip()
        
        if not success:
            logger.warning(f"Command failed (code {result.returncode}): {stderr}")
        else:
            logger.debug(f"Command succeeded")
            
        return success, stdout, stderr
        
    except subprocess.TimeoutExpired:
        logger.error(f"Command timed out after {timeout}s")
        return False, "", f"Command timed out after {timeout}s"
    except Exception as e:
        logger.error(f"Command error: {e}")
        return False, "", str(e)


def escape_applescript_string(text: str) -> str:
    """
    Escape a string for safe use in AppleScript.
    
    Args:
        text: Text to escape
        
    Returns:
        Escaped text safe for AppleScript
    """
    # Replace backslashes first, then quotes
    text = text.replace('\\', '\\\\')
    text = text.replace('"', '\\"')
    return text


def format_applescript(script: str) -> str:
    """
    Format AppleScript with proper line breaks and indentation.
    
    Args:
        script: Raw AppleScript
        
    Returns:
        Formatted AppleScript
    """
    lines = script.strip().split('\n')
    cleaned_lines = [line.strip() for line in lines if line.strip()]
    return '\n'.join(cleaned_lines)


# Pre-defined AppleScript snippets for common operations
APPLESCRIPT_TEMPLATES = {
    "open_app": '''
        tell application "{app_name}"
            activate
            if "{app_name}" is "Finder" then
                tell application "Finder"
                    if (count of windows) is 0 then
                        make new Finder window
                    end if
                end tell
            else
                reopen
            end if
        end tell
    ''',
    
    "focus_app": '''
        tell application "{app_name}"
            activate
            reopen
        end tell
    ''',
    
    "type_text": '''
        tell application "System Events"
            keystroke "{text}"
        end tell
    ''',
    
    "key_combo": '''
        tell application "System Events"
            key code {key_code} using {modifiers}
        end tell
    ''',
    
    "chrome_new_tab": '''
        tell application "Google Chrome"
            activate
            tell front window to make new tab
        end tell
    ''',
    
    "chrome_open_url": '''
        tell application "Google Chrome"
            activate
            if (count of windows) = 0 then
                make new window
            end if
            set URL of active tab of front window to "{url}"
        end tell
    ''',
    
    "get_frontmost_app": '''
        tell application "System Events"
            name of first application process whose frontmost is true
        end tell
    '''
}


def get_applescript_template(template_name: str, **kwargs) -> str:
    """
    Get a formatted AppleScript template.
    
    Args:
        template_name: Name of template in APPLESCRIPT_TEMPLATES
        **kwargs: Variables to format into template
        
    Returns:
        Formatted AppleScript
    """
    if template_name not in APPLESCRIPT_TEMPLATES:
        raise ValueError(f"Unknown template: {template_name}")
        
    template = APPLESCRIPT_TEMPLATES[template_name]
    
    # Escape string arguments
    for key, value in kwargs.items():
        if isinstance(value, str):
            kwargs[key] = escape_applescript_string(value)
    
    formatted = template.format(**kwargs)
    return format_applescript(formatted)
