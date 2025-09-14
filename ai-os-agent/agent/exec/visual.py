"""
Visual feedback module for AI OS Agent
Provides screen capture, OCR, and visual navigation capabilities
"""

import logging
import time
import os
from typing import Optional, Tuple, List
import pyautogui
import pytesseract
from PIL import Image
import cv2
import numpy as np

logger = logging.getLogger(__name__)

# Configure pyautogui
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.5

class VisualFeedback:
    def __init__(self):
        """Initialize visual feedback system"""
        # Disable pyautogui failsafe for automation
        pyautogui.FAILSAFE = False
        logger.info("Visual feedback system initialized")
    
    def take_screenshot(self, save_path: Optional[str] = None) -> Optional[Image.Image]:
        """
        Take a screenshot of the entire screen
        
        Args:
            save_path: Optional path to save screenshot
            
        Returns:
            PIL Image object or None if failed
        """
        try:
            screenshot = pyautogui.screenshot()
            
            if save_path:
                os.makedirs(os.path.dirname(save_path), exist_ok=True)
                screenshot.save(save_path)
                logger.info(f"Screenshot saved to {save_path}")
            
            logger.info("Screenshot taken successfully")
            return screenshot
        except Exception as e:
            logger.error(f"Failed to take screenshot: {e}")
            return None
    
    def find_text_on_screen(self, text: str, confidence: float = 0.7) -> Optional[Tuple[int, int]]:
        """
        Find text on screen using OCR
        
        Args:
            text: Text to search for
            confidence: Confidence threshold (0.0 to 1.0)
            
        Returns:
            (x, y) coordinates of text center, or None if not found
        """
        try:
            # Take screenshot
            screenshot = self.take_screenshot()
            if not screenshot:
                return None
            
            # Convert to format for OCR
            screenshot_np = np.array(screenshot)
            gray = cv2.cvtColor(screenshot_np, cv2.COLOR_RGB2GRAY)
            
            # Run OCR
            data = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DICT)
            
            # Look for matches
            for i, word in enumerate(data['text']):
                if word and text.lower() in word.lower():
                    conf = float(data['conf'][i])
                    if conf >= confidence * 100:
                        x = data['left'][i]
                        y = data['top'][i]
                        w = data['width'][i]
                        h = data['height'][i]
                        
                        center_x = x + w // 2
                        center_y = y + h // 2
                        
                        logger.info(f"Found text '{text}' at ({center_x}, {center_y}) with confidence {conf:.1f}")
                        return (center_x, center_y)
            
            logger.info(f"Text '{text}' not found on screen")
            return None
        except Exception as e:
            logger.error(f"Error finding text: {e}")
            return None
    
    def click_on_text(self, text: str, confidence: float = 0.7) -> bool:
        """
        Find and click on text on screen
        
        Args:
            text: Text to find and click
            confidence: Confidence threshold (0.0 to 1.0)
            
        Returns:
            True if successful, False otherwise
        """
        coords = self.find_text_on_screen(text, confidence)
        if coords:
            try:
                pyautogui.click(coords[0], coords[1])
                logger.info(f"Clicked on text '{text}' at {coords}")
                time.sleep(0.5)  # Small delay after click
                return True
            except Exception as e:
                logger.error(f"Failed to click on text '{text}': {e}")
        return False
    
    def find_image_on_screen(self, image_path: str, confidence: float = 0.8) -> Optional[Tuple[int, int]]:
        """
        Find image on screen using template matching
        
        Args:
            image_path: Path to template image
            confidence: Confidence threshold (0.0 to 1.0)
            
        Returns:
            (x, y) coordinates of image center, or None if not found
        """
        try:
            if not os.path.exists(image_path):
                logger.error(f"Template image not found: {image_path}")
                return None
            
            location = pyautogui.locateOnScreen(image_path, confidence=confidence)
            if location:
                center_x = location.left + location.width // 2
                center_y = location.top + location.height // 2
                logger.info(f"Found image at ({center_x}, {center_y})")
                return (center_x, center_y)
            else:
                logger.info(f"Image not found on screen: {image_path}")
                return None
        except Exception as e:
            logger.error(f"Error finding image: {e}")
            return None
    
    def click_on_image(self, image_path: str, confidence: float = 0.8) -> bool:
        """
        Find and click on image on screen
        
        Args:
            image_path: Path to template image
            confidence: Confidence threshold (0.0 to 1.0)
            
        Returns:
            True if successful, False otherwise
        """
        coords = self.find_image_on_screen(image_path, confidence)
        if coords:
            try:
                pyautogui.click(coords[0], coords[1])
                logger.info(f"Clicked on image at {coords}")
                time.sleep(0.5)
                return True
            except Exception as e:
                logger.error(f"Failed to click on image: {e}")
        return False
    
    def wait_for_text(self, text: str, timeout: float = 10.0, confidence: float = 0.7) -> bool:
        """
        Wait for text to appear on screen
        
        Args:
            text: Text to wait for
            timeout: Maximum time to wait in seconds
            confidence: Confidence threshold (0.0 to 1.0)
            
        Returns:
            True if text appeared, False if timeout
        """
        start_time = time.time()
        while time.time() - start_time < timeout:
            if self.find_text_on_screen(text, confidence):
                logger.info(f"Text '{text}' appeared after {time.time() - start_time:.1f}s")
                return True
            time.sleep(1.0)
        
        logger.warning(f"Text '{text}' did not appear within {timeout}s")
        return False
    
    def get_screen_text(self) -> List[str]:
        """
        Get all readable text from current screen
        
        Returns:
            List of text strings found on screen
        """
        try:
            screenshot = self.take_screenshot()
            if not screenshot:
                return []
            
            # Convert to format for OCR
            screenshot_np = np.array(screenshot)
            gray = cv2.cvtColor(screenshot_np, cv2.COLOR_RGB2GRAY)
            
            # Run OCR
            text = pytesseract.image_to_string(gray)
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            
            logger.info(f"Found {len(lines)} lines of text on screen")
            return lines
        except Exception as e:
            logger.error(f"Error getting screen text: {e}")
            return []
    
    def move_mouse(self, x: int, y: int) -> bool:
        """
        Move mouse to specified coordinates
        
        Args:
            x: X coordinate
            y: Y coordinate
            
        Returns:
            True if successful, False otherwise
        """
        try:
            pyautogui.moveTo(x, y)
            logger.info(f"Moved mouse to ({x}, {y})")
            return True
        except Exception as e:
            logger.error(f"Failed to move mouse: {e}")
            return False
    
    def click_at(self, x: int, y: int, button: str = "left") -> bool:
        """
        Click at specific coordinates
        
        Args:
            x: X coordinate
            y: Y coordinate  
            button: Mouse button ("left", "right", "middle")
            
        Returns:
            True if successful, False otherwise
        """
        try:
            pyautogui.click(x, y, button=button)
            logger.info(f"Clicked {button} button at ({x}, {y})")
            time.sleep(0.5)
            return True
        except Exception as e:
            logger.error(f"Failed to click at ({x}, {y}): {e}")
            return False

# Global instance
visual_feedback = VisualFeedback()

# Convenience functions
def take_screenshot(save_path: Optional[str] = None) -> Optional[Image.Image]:
    return visual_feedback.take_screenshot(save_path)

def find_text_on_screen(text: str, confidence: float = 0.7) -> Optional[Tuple[int, int]]:
    return visual_feedback.find_text_on_screen(text, confidence)

def click_on_text(text: str, confidence: float = 0.7) -> bool:
    return visual_feedback.click_on_text(text, confidence)

def find_image_on_screen(image_path: str, confidence: float = 0.8) -> Optional[Tuple[int, int]]:
    return visual_feedback.find_image_on_screen(image_path, confidence)

def click_on_image(image_path: str, confidence: float = 0.8) -> bool:
    return visual_feedback.click_on_image(image_path, confidence)

def wait_for_text(text: str, timeout: float = 10.0, confidence: float = 0.7) -> bool:
    return visual_feedback.wait_for_text(text, timeout, confidence)

def get_screen_text() -> List[str]:
    return visual_feedback.get_screen_text()

def move_mouse(x: int, y: int) -> bool:
    return visual_feedback.move_mouse(x, y)

def click_at(x: int, y: int, button: str = "left") -> bool:
    return visual_feedback.click_at(x, y, button)
