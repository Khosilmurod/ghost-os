"""Text typing functionality using AppleScript."""

import time
import logging
from typing import Tuple
from .keys import type_text as _type_text

logger = logging.getLogger(__name__)


def type_text_slowly(text: str, delay_ms: int = 50) -> Tuple[bool, str]:
    """
    Type text with a delay between characters.
    
    Args:
        text: Text to type
        delay_ms: Delay in milliseconds between characters
        
    Returns:
        Tuple of (success, message)
    """
    try:
        if not text:
            return False, "Empty text"
        
        delay_seconds = delay_ms / 1000.0
        
        for char in text:
            success, message = _type_text(char)
            if not success:
                return False, f"Failed to type character '{char}': {message}"
            
            if delay_ms > 0:
                time.sleep(delay_seconds)
        
        logger.info(f"Successfully typed text slowly: {text[:50]}{'...' if len(text) > 50 else ''}")
        return True, f"Typed text slowly: {text[:50]}{'...' if len(text) > 50 else ''}"
        
    except Exception as e:
        logger.error(f"Error typing text slowly: {e}")
        return False, f"Error typing text slowly: {str(e)}"


def type_text_fast(text: str) -> Tuple[bool, str]:
    """
    Type text quickly (wrapper around keys.type_text).
    
    Args:
        text: Text to type
        
    Returns:
        Tuple of (success, message)
    """
    return _type_text(text)


# Re-export the main function for convenience
type_text = type_text_fast
