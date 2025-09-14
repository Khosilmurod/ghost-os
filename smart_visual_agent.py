#!/usr/bin/env python3
"""
Smart Visual Agent with Adaptive Screenshot Analysis
Analyzes each screenshot and adapts behavior based on visual feedback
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
import pytesseract
import re

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class UIElement:
    """Represents a detected UI element"""
    type: str  # button, link, input, search_bar, nav_item, etc.
    bbox: Tuple[int, int, int, int]  # x, y, width, height
    confidence: float
    text: Optional[str] = None
    clickable: bool = True
    visual_features: Optional[Dict[str, Any]] = None

@dataclass
class PageState:
    """Represents the current state of the page"""
    page_type: str  # "github_home", "search_results", "repo_page", etc.
    key_elements: List[UIElement]
    search_bar_present: bool = False
    navigation_present: bool = False
    content_loaded: bool = False
    confidence: float = 0.0

class SmartVisualAgent:
    """Visual agent that adapts based on screenshot analysis"""
    
    def __init__(self):
        self.screenshot_path = "/tmp/smart_agent_screenshot.png"
        self.last_screenshot = None
        self.page_history = []
        self.current_goal = None
        self.step_count = 0
        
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
            
            pil_image = Image.open(self.screenshot_path)
            cv_image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
            self.last_screenshot = cv_image
            return cv_image
        except Exception as e:
            logger.error(f"Failed to load screenshot: {e}")
            return None
    
    def analyze_page_state(self, image: np.ndarray) -> PageState:
        """Analyze the current page state from screenshot"""
        logger.info("🔍 Analyzing current page state...")
        
        # Detect all UI elements
        elements = self.detect_all_elements(image)
        
        # Classify page type based on visual elements
        page_type = self.classify_page_type(image, elements)
        
        # Check for key interface elements
        search_bar = self.has_search_bar(elements)
        navigation = self.has_navigation(elements)
        content_loaded = self.is_content_loaded(image)
        
        state = PageState(
            page_type=page_type,
            key_elements=elements,
            search_bar_present=search_bar,
            navigation_present=navigation,
            content_loaded=content_loaded,
            confidence=0.8
        )
        
        logger.info(f"📄 Page State: {page_type}")
        logger.info(f"🔍 Search bar: {'✅' if search_bar else '❌'}")
        logger.info(f"🧭 Navigation: {'✅' if navigation else '❌'}")
        logger.info(f"📱 Content loaded: {'✅' if content_loaded else '❌'}")
        
        return state
    
    def detect_all_elements(self, image: np.ndarray) -> List[UIElement]:
        """Comprehensive UI element detection"""
        elements = []
        
        # Convert to different color spaces
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        # Detect different types of elements
        elements.extend(self._detect_search_bars(gray))
        elements.extend(self._detect_buttons(gray))
        elements.extend(self._detect_links(hsv, gray))
        elements.extend(self._detect_navigation_items(gray))
        elements.extend(self._detect_input_fields(gray))
        elements.extend(self._detect_clickable_text(image))
        
        return elements
    
    def _detect_search_bars(self, gray: np.ndarray) -> List[UIElement]:
        """Detect search bar elements specifically"""
        elements = []
        
        # Search bars are typically wide, horizontal rectangles
        edges = cv2.Canny(gray, 50, 150)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            
            # Search bars: wide, not too tall, reasonable aspect ratio
            aspect_ratio = w / h if h > 0 else 0
            if (200 < w < 800 and 25 < h < 60 and aspect_ratio > 4):
                # Extract text to confirm it's a search bar
                roi = gray[y:y+h, x:x+w]
                try:
                    text = pytesseract.image_to_string(roi).strip().lower()
                    if any(keyword in text for keyword in ['search', 'find', 'type', '']):
                        elements.append(UIElement(
                            type="search_bar",
                            bbox=(x, y, w, h),
                            confidence=0.9,
                            text=text
                        ))
                except:
                    # If OCR fails, still consider it based on shape
                    elements.append(UIElement(
                        type="search_bar",
                        bbox=(x, y, w, h),
                        confidence=0.6
                    ))
        
        return elements
    
    def _detect_buttons(self, gray: np.ndarray) -> List[UIElement]:
        """Enhanced button detection"""
        elements = []
        
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            
            # Button-like dimensions
            if 30 < w < 300 and 15 < h < 60:
                area_ratio = cv2.contourArea(contour) / (w * h)
                if area_ratio > 0.3:
                    # Try to extract button text
                    roi = gray[y:y+h, x:x+w]
                    try:
                        text = pytesseract.image_to_string(roi, config='--psm 8').strip()
                        confidence = 0.8 if text else 0.6
                        elements.append(UIElement(
                            type="button",
                            bbox=(x, y, w, h),
                            confidence=confidence,
                            text=text if text else None
                        ))
                    except:
                        elements.append(UIElement(
                            type="button",
                            bbox=(x, y, w, h),
                            confidence=0.5
                        ))
        
        return elements
    
    def _detect_links(self, hsv: np.ndarray, gray: np.ndarray) -> List[UIElement]:
        """Enhanced link detection"""
        elements = []
        
        # Multiple blue ranges for links
        blue_ranges = [
            (np.array([100, 50, 50]), np.array([130, 255, 255])),  # Standard blue
            (np.array([90, 40, 40]), np.array([140, 255, 255]))    # Wider blue range
        ]
        
        for lower_blue, upper_blue in blue_ranges:
            blue_mask = cv2.inRange(hsv, lower_blue, upper_blue)
            contours, _ = cv2.findContours(blue_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                x, y, w, h = cv2.boundingRect(contour)
                
                if 20 < w < 400 and 10 < h < 40:
                    # Extract link text
                    roi = gray[y:y+h, x:x+w]
                    try:
                        text = pytesseract.image_to_string(roi, config='--psm 8').strip()
                        elements.append(UIElement(
                            type="link",
                            bbox=(x, y, w, h),
                            confidence=0.7,
                            text=text if text else None
                        ))
                    except:
                        elements.append(UIElement(
                            type="link",
                            bbox=(x, y, w, h),
                            confidence=0.5
                        ))
        
        return elements
    
    def _detect_navigation_items(self, gray: np.ndarray) -> List[UIElement]:
        """Detect navigation menu items"""
        elements = []
        
        # Navigation items are often in the top portion of the screen
        nav_region = gray[0:200, :]  # Top 200 pixels
        
        # Look for horizontal groupings of text (navigation menus)
        edges = cv2.Canny(nav_region, 30, 100)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            
            # Navigation items: moderate width, not too tall
            if 50 < w < 200 and 15 < h < 40:
                roi = nav_region[y:y+h, x:x+w]
                try:
                    text = pytesseract.image_to_string(roi, config='--psm 8').strip()
                    if text and len(text) > 2:
                        elements.append(UIElement(
                            type="nav_item",
                            bbox=(x, y, w, h),
                            confidence=0.7,
                            text=text
                        ))
                except:
                    pass
        
        return elements
    
    def _detect_input_fields(self, gray: np.ndarray) -> List[UIElement]:
        """Detect input fields"""
        elements = []
        
        edges = cv2.Canny(gray, 30, 100)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            epsilon = 0.02 * cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, epsilon, True)
            
            if len(approx) >= 4:
                x, y, w, h = cv2.boundingRect(contour)
                
                # Input field characteristics
                aspect_ratio = w / h if h > 0 else 0
                if w > h and 80 < w < 600 and 20 < h < 60 and aspect_ratio > 2:
                    elements.append(UIElement(
                        type="input",
                        bbox=(x, y, w, h),
                        confidence=0.6
                    ))
        
        return elements
    
    def _detect_clickable_text(self, image: np.ndarray) -> List[UIElement]:
        """Detect clickable text elements using OCR"""
        elements = []
        
        # Sample strategic areas for text
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        h, w = gray.shape
        
        # Define regions to check for text
        regions = [
            (0, 0, w, 150),           # Top navigation area
            (0, h-100, w, 100),       # Bottom area
            (w//4, h//4, w//2, h//2)  # Center area
        ]
        
        for x, y, rw, rh in regions:
            roi = gray[y:y+rh, x:x+rw]
            try:
                # Use OCR to find text
                data = pytesseract.image_to_data(roi, output_type=pytesseract.Output.DICT)
                
                for i in range(len(data['text'])):
                    if int(data['conf'][i]) > 50:  # Good confidence
                        text = data['text'][i].strip()
                        if text and len(text) > 2:
                            # Check if it looks like clickable text
                            if any(keyword in text.lower() for keyword in 
                                  ['repository', 'repo', 'star', 'fork', 'profile', 'sign', 'login']):
                                
                                tx, ty, tw, th = data['left'][i], data['top'][i], data['width'][i], data['height'][i]
                                elements.append(UIElement(
                                    type="clickable_text",
                                    bbox=(x + tx, y + ty, tw, th),
                                    confidence=0.8,
                                    text=text
                                ))
            except Exception as e:
                continue
        
        return elements
    
    def classify_page_type(self, image: np.ndarray, elements: List[UIElement]) -> str:
        """Classify what type of page we're currently on"""
        
        # Extract all text from elements
        all_text = " ".join([elem.text or "" for elem in elements]).lower()
        
        # GitHub-specific page classification
        if "github" in all_text:
            if "search" in all_text and "repository" in all_text:
                return "github_search"
            elif "repository" in all_text or "repo" in all_text:
                return "github_repositories"
            elif "profile" in all_text:
                return "github_profile"
            else:
                return "github_home"
        
        # Generic classifications
        if any(elem.type == "search_bar" for elem in elements):
            return "search_page"
        
        return "unknown_page"
    
    def has_search_bar(self, elements: List[UIElement]) -> bool:
        """Check if page has a search bar"""
        return any(elem.type == "search_bar" for elem in elements)
    
    def has_navigation(self, elements: List[UIElement]) -> bool:
        """Check if page has navigation elements"""
        return any(elem.type == "nav_item" for elem in elements)
    
    def is_content_loaded(self, image: np.ndarray) -> bool:
        """Check if page content appears to be loaded"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Check for sufficient visual content
        edges = cv2.Canny(gray, 50, 150)
        edge_density = np.sum(edges > 0) / edges.size
        
        return bool(edge_density > 0.02)  # Threshold for "loaded" content
    
    def decide_next_action(self, current_state: PageState, goal: str) -> Tuple[str, Dict[str, Any]]:
        """Decide what action to take based on current page state"""
        logger.info(f"🤔 Deciding next action for goal: '{goal}'")
        logger.info(f"📄 Current page: {current_state.page_type}")
        
        # Goal: Find repositories
        if "repo" in goal.lower():
            if current_state.page_type == "github_home":
                # Look for repositories link or search
                repo_elements = [e for e in current_state.key_elements 
                               if e.text and "repo" in e.text.lower()]
                
                if repo_elements:
                    return "click_element", {"element": repo_elements[0]}
                elif current_state.search_bar_present:
                    return "use_search", {"query": "repositories"}
                else:
                    return "use_keyboard_shortcut", {"key": "t"}  # GitHub goto
            
            elif current_state.page_type == "github_search":
                return "type_in_search", {"text": "repositories"}
            
            elif current_state.page_type == "github_repositories":
                # We're on repos page, look for first repo
                repo_links = [e for e in current_state.key_elements 
                            if e.type in ["link", "clickable_text"] and e.text]
                if repo_links:
                    return "click_element", {"element": repo_links[0]}
        
        # Default action
        if current_state.search_bar_present:
            return "use_search", {"query": "repositories"}
        else:
            return "explore_page", {}
    
    def execute_action(self, action: str, params: Dict[str, Any]) -> bool:
        """Execute the decided action"""
        logger.info(f"🎬 Executing: {action}")
        
        try:
            if action == "click_element":
                element = params["element"]
                return self.click_element(element)
            
            elif action == "use_search":
                search_elements = [e for e in self.last_page_state.key_elements 
                                 if e.type == "search_bar"]
                if search_elements:
                    search_bar = search_elements[0]
                    if self.click_element(search_bar):
                        time.sleep(0.5)
                        return self.type_text(params["query"])
                return False
            
            elif action == "type_in_search":
                return self.type_text(params["text"])
            
            elif action == "use_keyboard_shortcut":
                return self.press_key(params["key"])
            
            elif action == "explore_page":
                return self.scroll_and_explore()
            
        except Exception as e:
            logger.error(f"Action execution failed: {e}")
            return False
        
        return False
    
    def click_element(self, element: UIElement) -> bool:
        """Click on a UI element"""
        try:
            x, y, w, h = element.bbox
            center_x = x + w // 2
            center_y = y + h // 2
            
            logger.info(f"🖱️ Clicking {element.type} at ({center_x}, {center_y}) - '{element.text}'")
            
            # Enable accessibility for this session
            applescript = f'''
            tell application "System Events"
                click at {{{center_x}, {center_y}}}
            end tell
            '''
            
            result = subprocess.run(['osascript', '-e', applescript], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"✅ Successfully clicked {element.type}")
                time.sleep(1)
                return True
            else:
                logger.error(f"Click failed: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Click error: {e}")
            return False
    
    def type_text(self, text: str) -> bool:
        """Type text using system events"""
        try:
            logger.info(f"⌨️ Typing: '{text}'")
            
            applescript = f'''
            tell application "System Events"
                keystroke "{text}"
                delay 0.5
                key code 36
            end tell
            '''
            
            result = subprocess.run(['osascript', '-e', applescript], 
                                  capture_output=True, text=True)
            return result.returncode == 0
        except Exception as e:
            logger.error(f"Type error: {e}")
            return False
    
    def press_key(self, key: str) -> bool:
        """Press a keyboard key"""
        try:
            key_codes = {"t": 17, "space": 49, "enter": 36}
            code = key_codes.get(key, 17)
            
            logger.info(f"⌨️ Pressing key: '{key}'")
            
            applescript = f'''
            tell application "System Events"
                key code {code}
            end tell
            '''
            
            result = subprocess.run(['osascript', '-e', applescript], 
                                  capture_output=True, text=True)
            return result.returncode == 0
        except Exception as e:
            logger.error(f"Key press error: {e}")
            return False
    
    def scroll_and_explore(self) -> bool:
        """Scroll page to explore more content"""
        try:
            logger.info("📜 Scrolling to explore page")
            
            applescript = '''
            tell application "System Events"
                key code 49
                delay 1
            end tell
            '''
            
            subprocess.run(['osascript', '-e', applescript], capture_output=True)
            return True
        except Exception as e:
            logger.error(f"Scroll error: {e}")
            return False
    
    def open_browser_to_github(self) -> bool:
        """Open browser and navigate to GitHub"""
        try:
            subprocess.run(['open', '-a', 'Google Chrome', 'https://github.com'], check=True)
            logger.info("🚀 Opening GitHub in Chrome...")
            time.sleep(4)  # Wait for page to load
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to open browser: {e}")
            return False
    
    async def execute_smart_goal(self, goal: str):
        """Execute a goal using smart visual feedback"""
        print(f"\n🎯 SMART GOAL: {goal}")
        print("=" * 60)
        
        self.current_goal = goal
        self.step_count = 0
        max_steps = 10
        
        # Step 1: Open GitHub
        if not self.open_browser_to_github():
            print("❌ Failed to open GitHub")
            return
        
        # Main feedback loop
        for step in range(max_steps):
            self.step_count = step + 1
            print(f"\n🚀 STEP {self.step_count}/{max_steps}")
            print("-" * 40)
            
            # Take screenshot and analyze
            image = self.load_screenshot()
            if image is None:
                print("❌ Failed to take screenshot")
                continue
            
            # Analyze current state
            current_state = self.analyze_page_state(image)
            self.last_page_state = current_state
            
            # Decide next action based on visual analysis
            action, params = self.decide_next_action(current_state, goal)
            print(f"🎬 Action: {action}")
            
            # Execute the action
            success = self.execute_action(action, params)
            
            if success:
                print(f"✅ Step {self.step_count} completed successfully")
            else:
                print(f"⚠️ Step {self.step_count} had issues, continuing...")
            
            # Wait before next step
            time.sleep(2)
            
            # Check if goal is achieved (basic check)
            if current_state.page_type == "github_repositories":
                print("🎉 Successfully navigated to repositories!")
                break
        
        print(f"\n📊 Completed {self.step_count} steps")

def main():
    """Main function"""
    print("🧠 Smart Visual Agent")
    print("Adaptive screenshot analysis with visual feedback")
    print("=" * 60)
    
    agent = SmartVisualAgent()
    
    print("Choose mode:")
    print("1. Smart GitHub repository navigation")
    print("2. Analyze current screen")
    print("3. Custom goal")
    
    choice = input("Choice (1-3): ").strip()
    
    if choice == "1":
        asyncio.run(agent.execute_smart_goal("go to github, find my first repository and download it"))
    
    elif choice == "2":
        print("\n🔍 Analyzing current screen...")
        image = agent.load_screenshot()
        if image:
            state = agent.analyze_page_state(image)
            print(f"\n📄 Page Type: {state.page_type}")
            print(f"🔍 Search Bar: {'Yes' if state.search_bar_present else 'No'}")
            print(f"🧭 Navigation: {'Yes' if state.navigation_present else 'No'}")
            print(f"📱 Content Loaded: {'Yes' if state.content_loaded else 'No'}")
            print(f"\n📋 Found {len(state.key_elements)} UI elements:")
            
            for i, elem in enumerate(state.key_elements[:10]):  # Show first 10
                text_info = f" - '{elem.text}'" if elem.text else ""
                print(f"  {i+1}. {elem.type} at {elem.bbox}{text_info}")
    
    elif choice == "3":
        goal = input("Enter your goal: ").strip()
        if goal:
            asyncio.run(agent.execute_smart_goal(goal))
        else:
            print("No goal provided")
    
    else:
        print("Invalid choice")

if __name__ == "__main__":
    main()
