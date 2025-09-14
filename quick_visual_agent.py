#!/usr/bin/env python3
"""
Quick Visual UI Agent
Fast visual navigation without heavy OCR processing
"""

import cv2
import numpy as np
import subprocess
import time
import os
from typing import List, Tuple, Optional, Dict, Any
from dataclasses import dataclass
import asyncio
from PIL import Image
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class UIElement:
    """Represents a detected UI element"""
    type: str  # button, link, input, etc.
    bbox: Tuple[int, int, int, int]  # x, y, width, height
    confidence: float
    text: Optional[str] = None
    clickable: bool = True
    
class QuickVisualAgent:
    """Fast visual UI agent with minimal OCR"""
    
    def __init__(self):
        self.screenshot_path = "/tmp/visual_agent_screenshot.png"
        self.last_screenshot = None
        self.browser_bounds = None
        
    def take_screenshot(self) -> bool:
        """Take a screenshot using macOS screencapture"""
        try:
            subprocess.run(['screencapture', '-x', self.screenshot_path], 
                          check=True, capture_output=True)
            return os.path.exists(self.screenshot_path)
        except subprocess.CalledProcessError as e:
            logger.error(f"Screenshot failed: {e}")
            return False
    
    def load_screenshot(self) -> Optional[np.ndarray]:
        """Load the screenshot as OpenCV image"""
        try:
            if not self.take_screenshot():
                return None
            
            # Load with PIL first, then convert to OpenCV
            pil_image = Image.open(self.screenshot_path)
            cv_image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
            self.last_screenshot = cv_image
            return cv_image
        except Exception as e:
            logger.error(f"Failed to load screenshot: {e}")
            return None
    
    def detect_clickable_elements(self, image: np.ndarray) -> List[UIElement]:
        """Fast detection of clickable elements using computer vision"""
        elements = []
        
        # Convert to different color spaces for analysis
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        # Detect button-like rectangles
        elements.extend(self._detect_buttons(gray))
        
        # Detect links (usually blue-ish text)
        elements.extend(self._detect_links(hsv, gray))
        
        # Detect input fields
        elements.extend(self._detect_inputs(gray))
        
        return elements
    
    def _detect_buttons(self, gray: np.ndarray) -> List[UIElement]:
        """Detect button-like rectangular elements"""
        elements = []
        
        # Edge detection
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        
        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            # Get bounding rectangle
            x, y, w, h = cv2.boundingRect(contour)
            
            # Filter by size (likely buttons)
            if 20 < w < 300 and 10 < h < 60:
                area_ratio = cv2.contourArea(contour) / (w * h)
                if area_ratio > 0.3:  # Reasonably filled rectangle
                    elements.append(UIElement(
                        type="button",
                        bbox=(x, y, w, h),
                        confidence=0.7
                    ))
        
        return elements
    
    def _detect_links(self, hsv: np.ndarray, gray: np.ndarray) -> List[UIElement]:
        """Detect link-like elements (often blue text)"""
        elements = []
        
        # Define blue color range (common for links)
        lower_blue = np.array([100, 50, 50])
        upper_blue = np.array([130, 255, 255])
        
        # Create mask for blue regions
        blue_mask = cv2.inRange(hsv, lower_blue, upper_blue)
        
        # Find contours in blue regions
        contours, _ = cv2.findContours(blue_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            
            # Filter by size (likely text links)
            if 20 < w < 400 and 10 < h < 40:
                elements.append(UIElement(
                    type="link",
                    bbox=(x, y, w, h),
                    confidence=0.6
                ))
        
        return elements
    
    def _detect_inputs(self, gray: np.ndarray) -> List[UIElement]:
        """Detect input field elements"""
        elements = []
        
        # Edge detection
        edges = cv2.Canny(gray, 30, 100)
        
        # Find rectangular contours (input fields are usually rectangular)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            # Approximate contour
            epsilon = 0.02 * cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, epsilon, True)
            
            # Check if it's roughly rectangular (4 corners)
            if len(approx) >= 4:
                x, y, w, h = cv2.boundingRect(contour)
                
                # Filter by aspect ratio (input fields are usually wider than tall)
                if w > h and 50 < w < 500 and 15 < h < 50:
                    elements.append(UIElement(
                        type="input",
                        bbox=(x, y, w, h),
                        confidence=0.5
                    ))
        
        return elements
    
    def click_element(self, element: UIElement) -> bool:
        """Click on a detected element"""
        try:
            # Calculate center of element
            x, y, w, h = element.bbox
            center_x = x + w // 2
            center_y = y + h // 2
            
            # Use AppleScript to click
            applescript = f'''
            tell application "System Events"
                click at {{{center_x}, {center_y}}}
            end tell
            '''
            
            result = subprocess.run(['osascript', '-e', applescript], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"✅ Clicked {element.type} at ({center_x}, {center_y})")
                time.sleep(0.5)  # Brief pause after click
                return True
            else:
                logger.error(f"Click failed: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Click error: {e}")
            return False
    
    def open_browser_to_github(self) -> bool:
        """Open browser and navigate to GitHub"""
        try:
            # Open Chrome to GitHub
            subprocess.run(['open', '-a', 'Google Chrome', 'https://github.com'], check=True)
            logger.info("🚀 Opening GitHub in Chrome...")
            time.sleep(3)  # Wait for page to load
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to open browser: {e}")
            return False
    
    def scroll_page(self, direction: str = "down", amount: int = 3) -> bool:
        """Scroll the page"""
        try:
            key = "space" if direction == "down" else "shift-space"
            
            for _ in range(amount):
                applescript = f'''
                tell application "System Events"
                    key code {{"space": 49, "shift-space": 49}}["{key}"]
                    delay 0.2
                end tell
                '''
                
                subprocess.run(['osascript', '-e', applescript], 
                              capture_output=True)
            
            logger.info(f"📜 Scrolled {direction} x{amount}")
            return True
        except Exception as e:
            logger.error(f"Scroll failed: {e}")
            return False
    
    def find_and_click(self, target_text: str, element_type: Optional[str] = None) -> bool:
        """Find and click an element containing specific text"""
        try:
            image = self.load_screenshot()
            if image is None:
                return False
            
            elements = self.detect_clickable_elements(image)
            
            # Filter by type if specified
            if element_type:
                elements = [e for e in elements if e.type == element_type]
            
            # For now, click the first promising element
            # In a full implementation, we'd do OCR on each element to match text
            if elements:
                best_element = max(elements, key=lambda e: e.confidence)
                logger.info(f"🎯 Found {best_element.type} element, clicking...")
                return self.click_element(best_element)
            
            return False
        except Exception as e:
            logger.error(f"Find and click failed: {e}")
            return False
    
    def navigate_to_repositories(self) -> bool:
        """Navigate to user's repositories"""
        logger.info("🔍 Looking for repositories link...")
        
        # Try multiple strategies
        strategies = [
            lambda: self.find_and_click("repositories", "link"),
            lambda: self.find_and_click("repos", "link"),
            lambda: self.press_key("t"),  # GitHub shortcut for repos
        ]
        
        for strategy in strategies:
            if strategy():
                time.sleep(2)
                return True
        
        return False
    
    def press_key(self, key: str) -> bool:
        """Press a keyboard key"""
        try:
            applescript = f'''
            tell application "System Events"
                key code {{"t": 17}}["{key}"]
            end tell
            '''
            
            result = subprocess.run(['osascript', '-e', applescript], 
                                  capture_output=True)
            return result.returncode == 0
        except Exception as e:
            logger.error(f"Key press failed: {e}")
            return False
    
    async def run_github_demo(self):
        """Demo: Navigate to GitHub and find first repo"""
        print("\n🚀 Starting GitHub navigation demo...")
        
        # Step 1: Open GitHub
        if not self.open_browser_to_github():
            print("❌ Failed to open GitHub")
            return
        
        # Step 2: Take screenshot and analyze
        time.sleep(2)
        image = self.load_screenshot()
        if image is None:
            print("❌ Failed to take screenshot")
            return
        
        # Step 3: Find clickable elements
        elements = self.detect_clickable_elements(image)
        print(f"👁️ Found {len(elements)} clickable elements")
        
        for i, element in enumerate(elements[:5]):  # Show first 5
            print(f"  {i+1}. {element.type} at {element.bbox} (confidence: {element.confidence:.2f})")
        
        # Step 4: Try to navigate to repositories
        print("\n🔍 Attempting to find repositories...")
        
        # Look for sign in or profile elements first
        time.sleep(1)
        
        # Simple approach: press 't' (GitHub shortcut for goto)
        print("⌨️ Using GitHub shortcut 't' for navigation...")
        self.press_key("t")
        time.sleep(1)
        
        # Type "repos" to search
        subprocess.run(['osascript', '-e', '''
        tell application "System Events"
            keystroke "repos"
        end tell
        '''], capture_output=True)
        time.sleep(1)
        
        # Press enter
        subprocess.run(['osascript', '-e', '''
        tell application "System Events"
            key code 36
        end tell
        '''], capture_output=True)
        
        print("✅ Navigation attempt completed!")

def main():
    """Main function"""
    print("👁️ Quick Visual UI Agent")
    print("Fast visual navigation without heavy OCR")
    print("=" * 50)
    
    agent = QuickVisualAgent()
    
    print("Choose mode:")
    print("1. GitHub navigation demo")
    print("2. Interactive element detection")
    
    choice = input("Choice (1-2): ").strip()
    
    if choice == "1":
        asyncio.run(agent.run_github_demo())
    elif choice == "2":
        # Interactive mode
        print("\n👁️ Interactive Element Detection")
        print("Taking screenshot and analyzing...")
        
        image = agent.load_screenshot()
        if image is None:
            print("❌ Failed to take screenshot")
            return
        
        elements = agent.detect_clickable_elements(image)
        print(f"\n👁️ Found {len(elements)} clickable elements:")
        
        for i, element in enumerate(elements):
            print(f"  {i+1}. {element.type} at {element.bbox} (confidence: {element.confidence:.2f})")
        
        # Ask which to click
        if elements:
            try:
                idx = int(input(f"\nWhich element to click? (1-{len(elements)}): ")) - 1
                if 0 <= idx < len(elements):
                    agent.click_element(elements[idx])
                else:
                    print("Invalid choice")
            except ValueError:
                print("Invalid input")
    else:
        print("Invalid choice")

if __name__ == "__main__":
    main()
