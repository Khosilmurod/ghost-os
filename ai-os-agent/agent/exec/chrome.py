"""Google Chrome control using AppleScript."""

import logging
from typing import Tuple
from ..utils.shell import run_applescript, escape_applescript_string

logger = logging.getLogger(__name__)


def new_tab() -> Tuple[bool, str]:
    """
    Open a new tab in Chrome.
    
    Returns:
        Tuple of (success, message)
    """
    try:
        script = '''
            tell application "Google Chrome"
                activate
                if (count of windows) = 0 then
                    make new window
                else
                    tell front window to make new tab
                end if
            end tell
        '''
        
        success, stdout, stderr = run_applescript(script)
        
        if success:
            logger.info("Successfully opened new Chrome tab")
            return True, "Opened new tab in Chrome"
        else:
            logger.error(f"Failed to open new Chrome tab: {stderr}")
            return False, f"Failed to open new tab: {stderr}"
            
    except Exception as e:
        logger.error(f"Error opening new Chrome tab: {e}")
        return False, f"Error opening new tab: {str(e)}"


def open_url(url: str) -> Tuple[bool, str]:
    """
    Open a URL in Chrome.
    
    Args:
        url: URL to open
        
    Returns:
        Tuple of (success, message)
    """
    try:
        if not url:
            return False, "Empty URL"
        
        # Ensure URL has protocol
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        escaped_url = escape_applescript_string(url)
        
        script = f'''
            tell application "Google Chrome"
                activate
                if (count of windows) = 0 then
                    make new window
                end if
                set URL of active tab of front window to "{escaped_url}"
            end tell
        '''
        
        success, stdout, stderr = run_applescript(script)
        
        if success:
            logger.info(f"Successfully opened URL in Chrome: {url}")
            return True, f"Opened URL: {url}"
        else:
            logger.error(f"Failed to open URL {url}: {stderr}")
            return False, f"Failed to open URL: {stderr}"
            
    except Exception as e:
        logger.error(f"Error opening URL {url}: {e}")
        return False, f"Error opening URL: {str(e)}"


def new_tab_with_url(url: str) -> Tuple[bool, str]:
    """
    Open a new tab and navigate to URL.
    
    Args:
        url: URL to open in new tab
        
    Returns:
        Tuple of (success, message)
    """
    try:
        if not url:
            return False, "Empty URL"
        
        # Ensure URL has protocol
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        escaped_url = escape_applescript_string(url)
        
        script = f'''
            tell application "Google Chrome"
                activate
                if (count of windows) = 0 then
                    make new window
                else
                    tell front window to make new tab
                end if
                set URL of active tab of front window to "{escaped_url}"
            end tell
        '''
        
        success, stdout, stderr = run_applescript(script)
        
        if success:
            logger.info(f"Successfully opened URL in new Chrome tab: {url}")
            return True, f"Opened new tab with URL: {url}"
        else:
            logger.error(f"Failed to open URL {url} in new tab: {stderr}")
            return False, f"Failed to open URL in new tab: {stderr}"
            
    except Exception as e:
        logger.error(f"Error opening URL {url} in new tab: {e}")
        return False, f"Error opening URL in new tab: {str(e)}"


def get_current_url() -> Tuple[bool, str]:
    """
    Get the URL of the current tab in Chrome.
    
    Returns:
        Tuple of (success, url_or_error_message)
    """
    try:
        script = '''
            tell application "Google Chrome"
                if (count of windows) > 0 then
                    return URL of active tab of front window
                else
                    return ""
                end if
            end tell
        '''
        
        success, stdout, stderr = run_applescript(script)
        
        if success:
            url = stdout.strip()
            logger.debug(f"Current Chrome URL: {url}")
            return True, url
        else:
            logger.error(f"Failed to get current Chrome URL: {stderr}")
            return False, f"Failed to get current URL: {stderr}"
            
    except Exception as e:
        logger.error(f"Error getting current Chrome URL: {e}")
        return False, f"Error getting current URL: {str(e)}"


def get_current_title() -> Tuple[bool, str]:
    """
    Get the title of the current tab in Chrome.
    
    Returns:
        Tuple of (success, title_or_error_message)
    """
    try:
        script = '''
            tell application "Google Chrome"
                if (count of windows) > 0 then
                    return title of active tab of front window
                else
                    return ""
                end if
            end tell
        '''
        
        success, stdout, stderr = run_applescript(script)
        
        if success:
            title = stdout.strip()
            logger.debug(f"Current Chrome title: {title}")
            return True, title
        else:
            logger.error(f"Failed to get current Chrome title: {stderr}")
            return False, f"Failed to get current title: {stderr}"
            
    except Exception as e:
        logger.error(f"Error getting current Chrome title: {e}")
        return False, f"Error getting current title: {str(e)}"


def close_tab() -> Tuple[bool, str]:
    """
    Close the current tab in Chrome.
    
    Returns:
        Tuple of (success, message)
    """
    try:
        script = '''
            tell application "Google Chrome"
                if (count of windows) > 0 then
                    close active tab of front window
                end if
            end tell
        '''
        
        success, stdout, stderr = run_applescript(script)
        
        if success:
            logger.info("Successfully closed Chrome tab")
            return True, "Closed current tab"
        else:
            logger.error(f"Failed to close Chrome tab: {stderr}")
            return False, f"Failed to close tab: {stderr}"
            
    except Exception as e:
        logger.error(f"Error closing Chrome tab: {e}")
        return False, f"Error closing tab: {str(e)}"


def focus_address_bar() -> Tuple[bool, str]:
    """
    Focus the address bar in Chrome (equivalent to CMD+L).
    
    Returns:
        Tuple of (success, message)
    """
    try:
        script = '''
            tell application "Google Chrome"
                activate
            end tell
            tell application "System Events"
                key code 37 using command down
            end tell
        '''
        
        success, stdout, stderr = run_applescript(script)
        
        if success:
            logger.info("Successfully focused Chrome address bar")
            return True, "Focused address bar"
        else:
            logger.error(f"Failed to focus Chrome address bar: {stderr}")
            return False, f"Failed to focus address bar: {stderr}"
            
    except Exception as e:
        logger.error(f"Error focusing Chrome address bar: {e}")
        return False, f"Error focusing address bar: {str(e)}"


def reload_page() -> Tuple[bool, str]:
    """
    Reload the current page in Chrome (equivalent to CMD+R).
    
    Returns:
        Tuple of (success, message)
    """
    try:
        script = '''
            tell application "Google Chrome"
                activate
                reload active tab of front window
            end tell
        '''
        
        success, stdout, stderr = run_applescript(script)
        
        if success:
            logger.info("Successfully reloaded Chrome page")
            return True, "Reloaded page"
        else:
            logger.error(f"Failed to reload Chrome page: {stderr}")
            return False, f"Failed to reload page: {stderr}"
            
    except Exception as e:
        logger.error(f"Error reloading Chrome page: {e}")
        return False, f"Error reloading page: {str(e)}"


def execute_javascript(js_code: str) -> Tuple[bool, str]:
    """
    Execute JavaScript in the current Chrome tab.
    Note: This is intentionally limited for security.
    
    Args:
        js_code: Simple JavaScript code to execute
        
    Returns:
        Tuple of (success, result_or_error_message)
    """
    try:
        # Basic safety check - only allow very simple JS
        if any(danger in js_code.lower() for danger in ['eval', 'function', 'document.write', 'innerhtml', 'script']):
            return False, "JavaScript code contains potentially unsafe patterns"
        
        if len(js_code) > 200:
            return False, "JavaScript code too long for safety"
        
        escaped_js = escape_applescript_string(js_code)
        
        script = f'''
            tell application "Google Chrome"
                set result to execute active tab of front window javascript "{escaped_js}"
                return result
            end tell
        '''
        
        success, stdout, stderr = run_applescript(script, timeout=5)
        
        if success:
            logger.info(f"Successfully executed JavaScript: {js_code[:50]}...")
            return True, stdout
        else:
            logger.error(f"Failed to execute JavaScript: {stderr}")
            return False, f"Failed to execute JavaScript: {stderr}"
            
    except Exception as e:
        logger.error(f"Error executing JavaScript: {e}")
        return False, f"Error executing JavaScript: {str(e)}"
