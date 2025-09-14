"""Key combination handling using AppleScript."""

import logging
from typing import Tuple, Dict
from ..utils.shell import run_applescript, escape_applescript_string

logger = logging.getLogger(__name__)


# Key code mappings for common keys
KEY_CODES = {
    "A": 0, "B": 11, "C": 8, "D": 2, "E": 14, "F": 3, "G": 5, "H": 4, "I": 34, "J": 38,
    "K": 40, "L": 37, "M": 46, "N": 45, "O": 31, "P": 35, "Q": 12, "R": 15, "S": 1,
    "T": 17, "U": 32, "V": 9, "W": 13, "X": 7, "Y": 16, "Z": 6,
    
    "1": 18, "2": 19, "3": 20, "4": 21, "5": 23, "6": 22, "7": 26, "8": 28, "9": 25, "0": 29,
    
    "RETURN": 36, "ENTER": 36, "TAB": 48, "SPACE": 49, "DELETE": 51, "ESCAPE": 53,
    "BACKSPACE": 51, "ESC": 53,
    
    "F1": 122, "F2": 120, "F3": 99, "F4": 118, "F5": 96, "F6": 97, "F7": 98, "F8": 100,
    "F9": 101, "F10": 109, "F11": 103, "F12": 111,
    
    "LEFT": 123, "RIGHT": 124, "DOWN": 125, "UP": 126,
    "HOME": 115, "END": 119, "PAGE_UP": 116, "PAGE_DOWN": 121,
    
    "MINUS": 27, "EQUAL": 24, "LEFT_BRACKET": 33, "RIGHT_BRACKET": 30,
    "BACKSLASH": 42, "SEMICOLON": 41, "QUOTE": 39, "COMMA": 43, "PERIOD": 47, "SLASH": 44,
    "GRAVE": 50
}


def send_key_combo(key_combo: str) -> Tuple[bool, str]:
    """
    Send a key combination using AppleScript.
    
    Args:
        key_combo: Key combination like "CMD+L", "CMD+SHIFT+T", "ENTER"
        
    Returns:
        Tuple of (success, message)
    """
    try:
        # Parse the key combination
        parts = [part.strip().upper() for part in key_combo.split('+')]
        
        if not parts:
            return False, "Empty key combination"
        
        # The last part is the main key, others are modifiers
        main_key = parts[-1]
        modifiers = parts[:-1]
        
        # Build the AppleScript
        script = _build_key_script(main_key, modifiers)
        if not script:
            return False, f"Could not build script for key combo: {key_combo}"
        
        success, stdout, stderr = run_applescript(script)
        
        if success:
            logger.info(f"Successfully sent key combo: {key_combo}")
            return True, f"Sent key combo: {key_combo}"
        else:
            logger.error(f"Failed to send key combo {key_combo}: {stderr}")
            return False, f"Failed to send key combo: {stderr}"
            
    except Exception as e:
        logger.error(f"Error sending key combo {key_combo}: {e}")
        return False, f"Error sending key combo: {str(e)}"


def _build_key_script(main_key: str, modifiers: list) -> str:
    """Build AppleScript for key combination."""
    
    # Check if main key is a single character or special key
    if len(main_key) == 1 and main_key.isalpha():
        # Single letter - use keystroke
        key_part = f'keystroke "{main_key.lower()}"'
    elif main_key in KEY_CODES:
        # Special key - use key code
        key_code = KEY_CODES[main_key]
        key_part = f'key code {key_code}'
    else:
        # Try to treat as literal character
        escaped_key = escape_applescript_string(main_key.lower())
        key_part = f'keystroke "{escaped_key}"'
    
    # Build modifiers list
    modifier_flags = []
    for mod in modifiers:
        if mod in ["CMD", "COMMAND"]:
            modifier_flags.append("command down")
        elif mod in ["SHIFT"]:
            modifier_flags.append("shift down")
        elif mod in ["ALT", "OPTION"]:
            modifier_flags.append("option down")
        elif mod in ["CTRL", "CONTROL"]:
            modifier_flags.append("control down")
        else:
            logger.warning(f"Unknown modifier: {mod}")
    
    # Build the complete script
    if modifier_flags:
        using_clause = f" using {{{', '.join(modifier_flags)}}}"
    else:
        using_clause = ""
    
    script = f'''
        tell application "System Events"
            {key_part}{using_clause}
        end tell
    '''
    
    return script.strip()


def type_text(text: str) -> Tuple[bool, str]:
    """
    Type text using AppleScript.
    
    Args:
        text: Text to type
        
    Returns:
        Tuple of (success, message)
    """
    try:
        if not text:
            return False, "Empty text"
        
        # Escape the text for AppleScript
        escaped_text = escape_applescript_string(text)
        
        script = f'''
            tell application "System Events"
                keystroke "{escaped_text}"
            end tell
        '''
        
        success, stdout, stderr = run_applescript(script)
        
        if success:
            logger.info(f"Successfully typed text: {text[:50]}{'...' if len(text) > 50 else ''}")
            return True, f"Typed text: {text[:50]}{'...' if len(text) > 50 else ''}"
        else:
            logger.error(f"Failed to type text: {stderr}")
            return False, f"Failed to type text: {stderr}"
            
    except Exception as e:
        logger.error(f"Error typing text: {e}")
        return False, f"Error typing text: {str(e)}"


# Common key combinations for reference
COMMON_KEY_COMBOS = {
    "copy": "CMD+C",
    "paste": "CMD+V", 
    "cut": "CMD+X",
    "undo": "CMD+Z",
    "redo": "CMD+SHIFT+Z",
    "select_all": "CMD+A",
    "save": "CMD+S",
    "open": "CMD+O",
    "new": "CMD+N",
    "find": "CMD+F",
    "print": "CMD+P",
    "new_tab": "CMD+T",
    "close_tab": "CMD+W",
    "address_bar": "CMD+L",
    "refresh": "CMD+R",
    "back": "CMD+LEFT",
    "forward": "CMD+RIGHT",
    "zoom_in": "CMD+PLUS",
    "zoom_out": "CMD+MINUS",
    "full_screen": "CMD+CTRL+F"
}


def normalize_key_combo(key_combo: str) -> str:
    """
    Normalize a key combination name.
    
    Args:
        key_combo: Key combo name or actual combo
        
    Returns:
        Normalized key combination
    """
    lookup_name = key_combo.lower().strip()
    
    # Check if it's a known common combo
    if lookup_name in COMMON_KEY_COMBOS:
        return COMMON_KEY_COMBOS[lookup_name]
    
    # Return as-is if not found
    return key_combo


def validate_key_combo(key_combo: str, denied_combos: set) -> Tuple[bool, str]:
    """
    Validate that a key combination is safe to use.
    
    Args:
        key_combo: Key combination to validate
        denied_combos: Set of denied key combinations
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    normalized = key_combo.upper().strip()
    
    # Check against denied list
    for denied in denied_combos:
        if denied.upper() == normalized:
            return False, f"Key combination '{key_combo}' is not allowed"
    
    # Check for potentially dangerous patterns
    dangerous_patterns = [
        "CMD+Q",  # Quit application
        "CMD+OPTION+ESC",  # Force quit
        "CMD+SHIFT+DELETE",  # Empty trash
        "POWER",  # Power button combinations
        "RESTART", 
        "SHUTDOWN"
    ]
    
    for pattern in dangerous_patterns:
        if pattern in normalized:
            return False, f"Key combination contains dangerous pattern: {pattern}"
    
    return True, ""
