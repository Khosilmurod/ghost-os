#!/usr/bin/env python3
"""
Visual UI Agent - Human-like UI understanding and navigation
Uses computer vision to detect and interact with UI elements intelligently
"""

import asyncio
import time
import subprocess
import logging
import os
import re
import json
from PIL import Image, ImageDraw
import pytesseract
import cv2
import numpy as np
from typing import List, Optional, Tuple, Dict, Any
from anthropic import Anthropic

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

class UIElement:
    """Represents a detected UI element"""
    def __init__(self, element_type: str, bbox: Tuple[int, int, int, int], 
                 text: str = "", confidence: float = 0.0, center: Optional[Tuple[int, int]] = None):
        self.type = element_type  # 'button', 'tab', 'card', 'link', 'input', etc.
        self.bbox = bbox  # (x, y, width, height)
        self.text = text
        self.confidence = confidence
        self.center = center or (bbox[0] + bbox[2]//2, bbox[1] + bbox[3]//2)
    
    def __repr__(self):
        return f"UIElement(type='{self.type}', text='{self.text}', bbox={self.bbox})"

class VisualUIAgent:
    """
    Visual UI Agent that understands and navigates UI like a human
    """
    
    def __init__(self):
        self.screenshot_dir = "/Users/khosilmurod/Desktop/web_screenshots"
        os.makedirs(self.screenshot_dir, exist_ok=True)
        self.step_counter = 0
        self.current_context = "unknown"
        self.browser_app = "Google Chrome"
        self.ui_elements = []  # Store detected UI elements
        
        # Initialize Anthropic client
        api_key = os.getenv('ANTHROPIC_API_KEY', '')
        if api_key:
            self.client = Anthropic(api_key=api_key)
            logger.info("🧠 Visual UI Agent initialized with AI")
        else:
            self.client = None
            logger.warning("⚠️ No API key - using visual heuristics only")
    
    def take_screenshot_with_analysis(self, name="step") -> str:
        """Take screenshot and immediately analyze UI elements"""
        self.step_counter += 1
        screenshot_path = f"{self.screenshot_dir}/{name}_{self.step_counter:03d}.png"
        
        result = subprocess.run([
            "screencapture", "-x", screenshot_path
        ], capture_output=True, timeout=5)
        
        if result.returncode == 0:
            # Detect context and UI elements immediately
            self.current_context = self.detect_context_visual(screenshot_path)
            self.ui_elements = self.detect_ui_elements(screenshot_path)
            
            logger.info(f"📸 {os.path.basename(screenshot_path)} ({self.current_context})")
            logger.info(f"🔍 Found {len(self.ui_elements)} UI elements")
            
            return screenshot_path
        return ""
    
    def detect_context_visual(self, screenshot_path: str) -> str:
        """Detect context using visual cues and text"""
        if not screenshot_path or not os.path.exists(screenshot_path):
            return "unknown"
        
        try:
            img = cv2.imread(screenshot_path)
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Quick OCR for context
            text = pytesseract.image_to_string(gray, config='--psm 6').lower()[:500]
            
            # Visual + text context detection
            if any(word in text for word in ['github', 'repositories', 'starred', 'pull requests']):
                return "github_web"
            elif any(word in text for word in ['instagram', 'stories', 'reels', 'explore']):
                return "instagram_web"
            elif any(word in text for word in ['vscode', 'explorer', '__pycache__']):
                return "vscode"
            elif any(word in text for word in ['telegram', 'saved messages', 'chats']):
                return "telegram_web"
            elif any(word in text for word in ['google', 'search']):
                return "browser_homepage"
            else:
                return "web_browser"
                
        except Exception as e:
            logger.error(f"Context detection failed: {e}")
            return "unknown"
    
    def detect_ui_elements(self, screenshot_path: str) -> List[UIElement]:
        """Detect UI elements using computer vision and OCR"""
        if not screenshot_path or not os.path.exists(screenshot_path):
            return []
        
        try:
            img = cv2.imread(screenshot_path)
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            elements = []
            
            # 1. Detect buttons using edge detection and contours
            elements.extend(self.detect_buttons(img, gray))
            
            # 2. Detect tabs and navigation elements
            elements.extend(self.detect_tabs(img, gray))
            
            # 3. Detect cards and content blocks
            elements.extend(self.detect_cards(img, gray))
            
            # 4. Detect links and clickable text
            elements.extend(self.detect_links(img, gray))
            
            # 5. Detect input fields
            elements.extend(self.detect_inputs(img, gray))
            
            # Filter overlapping elements and sort by confidence
            elements = self.filter_and_rank_elements(elements)
            
            return elements
            
        except Exception as e:
            logger.error(f"UI element detection failed: {e}")
            return []
    
    def detect_buttons(self, img: np.ndarray, gray: np.ndarray) -> List[UIElement]:
        """Detect button-like elements"""
        buttons = []
        
        try:
            # Method 1: Edge detection for rectangular buttons
            edges = cv2.Canny(gray, 50, 150)
            result = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            contours = result[0] if len(result) == 2 else result[1]
            
            for contour in contours:
                # Filter by size and shape
                area = cv2.contourArea(contour)
                if 100 < area < 50000:  # Reasonable button size
                    # Get bounding rectangle
                    x, y, w, h = cv2.boundingRect(contour)
                    
                    # Check aspect ratio (buttons are usually not too thin)
                    aspect_ratio = w / h if h > 0 else 0
                    if 0.2 < aspect_ratio < 10:
                        # Extract text from this region
                        roi = gray[y:y+h, x:x+w]
                        text = pytesseract.image_to_string(roi, config='--psm 8').strip()
                        
                        # Check if it looks like a button
                        button_keywords = ['sign', 'log', 'submit', 'save', 'delete', 'edit', 'create', 
                                         'new', 'add', 'remove', 'cancel', 'ok', 'yes', 'no', 'download']
                        
                        is_button = any(keyword in text.lower() for keyword in button_keywords)
                        confidence = 0.8 if is_button else 0.3
                        
                        if len(text.strip()) > 0:  # Has some text
                            buttons.append(UIElement('button', (x, y, w, h), text, confidence))
            
            # Method 2: Color-based detection for common button colors
            # Look for rounded rectangles with specific colors
            hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
            
            # Blue buttons (common for primary actions) 
            blue_mask = cv2.inRange(hsv, np.array([100, 100, 100]), np.array([130, 255, 255]))
            result = cv2.findContours(blue_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            blue_contours = result[0] if len(result) == 2 else result[1]
            
            for contour in blue_contours:
                area = cv2.contourArea(contour)
                if 200 < area < 20000:
                    x, y, w, h = cv2.boundingRect(contour)
                    roi = gray[y:y+h, x:x+w]
                    text = pytesseract.image_to_string(roi, config='--psm 8').strip()
                    
                    if len(text) > 0:
                        buttons.append(UIElement('button', (x, y, w, h), text, 0.7))
            
        except Exception as e:
            logger.error(f"Button detection failed: {e}")
        
        return buttons
    
    def detect_tabs(self, img: np.ndarray, gray: np.ndarray) -> List[UIElement]:
        """Detect tab navigation elements"""
        tabs = []
        
        try:
            # Look for horizontal sequences of clickable elements
            # Tabs are usually at the top and arranged horizontally
            height, width = gray.shape
            top_region = gray[0:height//4, :]  # Top quarter of screen
            
            # Get OCR data with positions for the top region
            data = pytesseract.image_to_data(top_region, output_type=pytesseract.Output.DICT)
            
            # Look for tab-like words
            tab_keywords = ['repositories', 'starred', 'following', 'followers', 'projects', 
                          'packages', 'home', 'profile', 'settings', 'explore', 'search',
                          'messages', 'notifications', 'activity', 'security', 'organizations']
            
            for i, text in enumerate(data['text']):
                if text.strip() and data['conf'][i] > 50:
                    text_lower = text.strip().lower()
                    
                    # Check if it's a tab-like word
                    is_tab = any(keyword in text_lower for keyword in tab_keywords)
                    
                    if is_tab or (len(text.strip()) < 20 and data['top'][i] < height//3):
                        x = data['left'][i]
                        y = data['top'][i]
                        w = data['width'][i]
                        h = data['height'][i]
                        
                        confidence = 0.9 if is_tab else 0.5
                        tabs.append(UIElement('tab', (x, y, w, h), text.strip(), confidence))
            
        except Exception as e:
            logger.error(f"Tab detection failed: {e}")
        
        return tabs
    
    def detect_cards(self, img: np.ndarray, gray: np.ndarray) -> List[UIElement]:
        """Detect card-like content blocks (like repository cards)"""
        cards = []
        
        try:
            # Method 1: Detect rectangular regions with shadows/borders
            # Apply morphological operations to find card-like structures
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 15))
            morph = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, kernel)
            
            # Find contours
            result = cv2.findContours(morph, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            contours = result[0] if len(result) == 2 else result[1]
            
            height, width = gray.shape
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if 1000 < area < width * height * 0.3:  # Reasonable card size
                    x, y, w, h = cv2.boundingRect(contour)
                    
                    # Cards usually have good aspect ratio and aren't too thin
                    aspect_ratio = w / h if h > 0 else 0
                    if 0.5 < aspect_ratio < 8:
                        # Extract text from card
                        roi = gray[y:y+h, x:x+w]
                        text = pytesseract.image_to_string(roi, config='--psm 6').strip()
                        
                        # Look for repository-like patterns
                        repo_pattern = r'^[\w\-\.]+/[\w\-\.]+$'
                        has_repo_name = any(re.match(repo_pattern, line.strip()) 
                                          for line in text.split('\n') if line.strip())
                        
                        confidence = 0.8 if has_repo_name else 0.4
                        
                        if len(text.strip()) > 10:  # Has substantial content
                            cards.append(UIElement('card', (x, y, w, h), text[:100], confidence))
            
        except Exception as e:
            logger.error(f"Card detection failed: {e}")
        
        return cards
    
    def detect_links(self, img: np.ndarray, gray: np.ndarray) -> List[UIElement]:
        """Detect clickable links"""
        links = []
        
        try:
            # Use OCR to find text, then filter for link-like patterns
            data = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DICT)
            
            for i, text in enumerate(data['text']):
                if text.strip() and data['conf'][i] > 40:
                    text_clean = text.strip()
                    
                    # Check for link patterns
                    is_link = (
                        'http' in text_clean.lower() or
                        '.com' in text_clean.lower() or
                        '/' in text_clean or
                        len(text_clean.split()) == 1  # Single word links
                    )
                    
                    if is_link:
                        x = data['left'][i]
                        y = data['top'][i]
                        w = data['width'][i]
                        h = data['height'][i]
                        
                        links.append(UIElement('link', (x, y, w, h), text_clean, 0.6))
            
        except Exception as e:
            logger.error(f"Link detection failed: {e}")
        
        return links
    
    def detect_inputs(self, img: np.ndarray, gray: np.ndarray) -> List[UIElement]:
        """Detect input fields and search boxes"""
        inputs = []
        
        try:
            # Look for rectangular regions that might be input fields
            edges = cv2.Canny(gray, 30, 100)
            result = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            contours = result[0] if len(result) == 2 else result[1]
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if 500 < area < 50000:  # Input field size range
                    x, y, w, h = cv2.boundingRect(contour)
                    
                    # Input fields are usually wider than they are tall
                    aspect_ratio = w / h if h > 0 else 0
                    if aspect_ratio > 2:  # Wide rectangles
                        # Check if there's placeholder text or nearby labels
                        roi = gray[max(0, y-20):y+h+20, x:x+w]
                        text = pytesseract.image_to_string(roi, config='--psm 6').strip()
                        
                        input_keywords = ['search', 'enter', 'type', 'username', 'password', 'email']
                        is_input = any(keyword in text.lower() for keyword in input_keywords)
                        
                        confidence = 0.7 if is_input else 0.3
                        inputs.append(UIElement('input', (x, y, w, h), text[:50], confidence))
            
        except Exception as e:
            logger.error(f"Input detection failed: {e}")
        
        return inputs
    
    def filter_and_rank_elements(self, elements: List[UIElement]) -> List[UIElement]:
        """Remove overlapping elements and rank by confidence"""
        if not elements:
            return []
        
        # Remove elements with very low confidence
        filtered = [e for e in elements if e.confidence > 0.2]
        
        # Remove heavily overlapping elements (keep the one with higher confidence)
        final_elements = []
        
        for elem in sorted(filtered, key=lambda x: x.confidence, reverse=True):
            # Check if it significantly overlaps with any existing element
            overlaps = False
            
            for existing in final_elements:
                overlap = self.calculate_overlap(elem.bbox, existing.bbox)
                if overlap > 0.7:  # 70% overlap threshold
                    overlaps = True
                    break
            
            if not overlaps:
                final_elements.append(elem)
        
        # Sort by type priority: tabs > buttons > cards > links > inputs
        type_priority = {'tab': 5, 'button': 4, 'card': 3, 'link': 2, 'input': 1}
        final_elements.sort(key=lambda x: (type_priority.get(x.type, 0), x.confidence), reverse=True)
        
        return final_elements[:20]  # Limit to top 20 elements
    
    def calculate_overlap(self, bbox1: Tuple[int, int, int, int], 
                         bbox2: Tuple[int, int, int, int]) -> float:
        """Calculate overlap ratio between two bounding boxes"""
        x1, y1, w1, h1 = bbox1
        x2, y2, w2, h2 = bbox2
        
        # Calculate intersection
        x_overlap = max(0, min(x1 + w1, x2 + w2) - max(x1, x2))
        y_overlap = max(0, min(y1 + h1, y2 + h2) - max(y1, y2))
        
        intersection = x_overlap * y_overlap
        
        # Calculate union
        area1 = w1 * h1
        area2 = w2 * h2
        union = area1 + area2 - intersection
        
        return intersection / union if union > 0 else 0
    
    def create_annotated_screenshot(self, screenshot_path: str, output_path: Optional[str] = None) -> str:
        """Create annotated screenshot showing detected UI elements"""
        if not output_path:
            output_path = screenshot_path.replace('.png', '_annotated.png')
        
        try:
            img = Image.open(screenshot_path)
            draw = ImageDraw.Draw(img)
            
            colors = {
                'button': 'red',
                'tab': 'blue', 
                'card': 'green',
                'link': 'orange',
                'input': 'purple'
            }
            
            for i, elem in enumerate(self.ui_elements):
                x, y, w, h = elem.bbox
                color = colors.get(elem.type, 'gray')
                
                # Draw bounding box
                draw.rectangle([x, y, x+w, y+h], outline=color, width=2)
                
                # Draw label
                label = f"{i+1}. {elem.type}: {elem.text[:15]}"
                draw.text((x, y-20), label, fill=color)
            
            img.save(output_path)
            logger.info(f"📸 Annotated screenshot saved: {os.path.basename(output_path)}")
            return output_path
            
        except Exception as e:
            logger.error(f"Annotation failed: {e}")
            return screenshot_path
    
    def ai_decide_next_action(self, goal: str) -> Dict[str, Any]:
        """Use AI to decide what UI element to interact with"""
        if not self.client or not self.ui_elements:
            return self.fallback_decision(goal)
        
        try:
            # Prepare UI elements summary
            elements_summary = []
            for i, elem in enumerate(self.ui_elements[:10]):
                elements_summary.append({
                    "id": i + 1,
                    "type": elem.type,
                    "text": elem.text[:50],
                    "confidence": round(elem.confidence, 2)
                })
            
            prompt = f"""
            I need to accomplish this goal: "{goal}"
            
            Current context: {self.current_context}
            
            Available UI elements I can interact with:
            {json.dumps(elements_summary, indent=2)}
            
            Based on the goal and available elements, what should I do next?
            
            Think like a human user navigating this interface:
            - If goal mentions "starred repos", look for a "starred" tab
            - If goal mentions "download", look for download buttons or links
            - If goal mentions "first repo", look for cards and pick the first one
            - If goal mentions "search", look for search inputs
            
            Return JSON with:
            {{
                "action": "click_element|scroll|type|navigate",
                "element_id": <number from list above, if clicking>,
                "reasoning": "explanation of why this element",
                "human_description": "what a human would say they're doing"
            }}
            """
            
            response = self.client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=500,
                messages=[{"role": "user", "content": prompt}]
            )
            
            decision_text = response.content[0].text.strip()
            if decision_text.startswith('```json'):
                decision_text = decision_text[7:-3]
            elif decision_text.startswith('```'):
                decision_text = decision_text[3:-3]
            
            decision = json.loads(decision_text)
            
            logger.info(f"🧠 AI Decision: {decision.get('human_description', 'No description')}")
            logger.info(f"💭 Reasoning: {decision['reasoning']}")
            
            return decision
            
        except Exception as e:
            logger.error(f"AI decision failed: {e}")
            return self.fallback_decision(goal)
    
    def fallback_decision(self, goal: str) -> Dict[str, Any]:
        """Fallback decision making without AI"""
        goal_lower = goal.lower()
        
        # Look for relevant elements based on goal keywords
        for i, elem in enumerate(self.ui_elements):
            elem_text_lower = elem.text.lower()
            
            if "starred" in goal_lower and "starred" in elem_text_lower:
                return {
                    "action": "click_element",
                    "element_id": i + 1,
                    "reasoning": "Found starred element for starred repos goal",
                    "human_description": f"Clicking on '{elem.text}' tab"
                }
            
            if "repo" in goal_lower and elem.type == "card":
                return {
                    "action": "click_element", 
                    "element_id": i + 1,
                    "reasoning": "Found repository card for repo-related goal",
                    "human_description": f"Clicking on repository card"
                }
            
            if "download" in goal_lower and "download" in elem_text_lower:
                return {
                    "action": "click_element",
                    "element_id": i + 1,
                    "reasoning": "Found download element",
                    "human_description": f"Clicking download button"
                }
        
        # Default fallback
        if self.ui_elements:
            elem = self.ui_elements[0]  # Highest confidence element
            return {
                "action": "click_element",
                "element_id": 1,
                "reasoning": "Clicking most confident UI element",
                "human_description": f"Clicking on '{elem.text}'"
            }
        
        return {
            "action": "scroll",
            "reasoning": "No suitable elements found, scrolling to find more",
            "human_description": "Scrolling down to find more content"
        }
    
    def execute_ui_action(self, decision: Dict[str, Any]) -> bool:
        """Execute the decided action on UI elements"""
        action = decision.get('action', '').lower()
        
        try:
            if action == 'click_element':
                element_id = decision.get('element_id', 1)
                if 1 <= element_id <= len(self.ui_elements):
                    elem = self.ui_elements[element_id - 1]
                    logger.info(f"🖱️ Clicking {elem.type}: '{elem.text}' at ({elem.center[0]}, {elem.center[1]})")
                    
                    # Click at element center
                    script = f'tell application "System Events" to click at {{{elem.center[0]}, {elem.center[1]}}}'
                    result = subprocess.run(["osascript", "-e", script], capture_output=True, timeout=3)
                    
                    if result.returncode == 0:
                        time.sleep(0.5)  # Wait for UI response
                        return True
                return False
            
            elif action == 'scroll':
                script = 'tell application "System Events" to key code 49'  # Space key
                result = subprocess.run(["osascript", "-e", script], capture_output=True, timeout=3)
                if result.returncode == 0:
                    logger.info("📜 Scrolled down")
                    time.sleep(0.3)
                    return True
                return False
            
            elif action == 'type':
                text = decision.get('text', '')
                if text:
                    escaped_text = text.replace('\\', '\\\\').replace('"', '\\"')
                    script = f'tell application "System Events" to keystroke "{escaped_text}"'
                    result = subprocess.run(["osascript", "-e", script], capture_output=True, timeout=3)
                    if result.returncode == 0:
                        logger.info(f"⌨️ Typed: {text}")
                        return True
                return False
            
            elif action == 'navigate':
                url = decision.get('url', '')
                if url:
                    return self.navigate_to_url(url)
                return False
            
            return False
            
        except Exception as e:
            logger.error(f"Action execution failed: {e}")
            return False
    
    def navigate_to_url(self, url: str) -> bool:
        """Navigate to URL in browser"""
        script = f'''
        tell application "{self.browser_app}"
            if (count of windows) = 0 then make new window
            set URL of active tab of front window to "{url}"
        end tell
        '''
        
        result = subprocess.run(["osascript", "-e", script], capture_output=True, timeout=5)
        if result.returncode == 0:
            logger.info(f"🌐 Navigated to: {url}")
            time.sleep(2)  # Wait for page load
            return True
        return False
    
    def focus_browser(self) -> bool:
        """Focus the browser window"""
        script = f'tell application "{self.browser_app}" to activate'
        result = subprocess.run(["osascript", "-e", script], capture_output=True, timeout=3)
        if result.returncode == 0:
            logger.info(f"🌐 Focused {self.browser_app}")
            time.sleep(0.5)
            return True
        return False
    
    async def visual_navigate(self, goal: str, max_steps: int = 10) -> bool:
        """Navigate using visual UI understanding"""
        logger.info(f"👁️ Visual navigation goal: {goal}")
        
        for step in range(1, max_steps + 1):
            logger.info(f"\n🚀 VISUAL STEP {step}/{max_steps}")
            logger.info("=" * 60)
            
            # Handle VS Code context
            if step == 1 and self.current_context == "vscode":
                logger.info("📱 In VS Code - focusing browser first...")
                self.focus_browser()
                time.sleep(1)
            
            # Take screenshot and analyze UI
            screenshot = self.take_screenshot_with_analysis(f"visual_step_{step}")
            if not screenshot:
                logger.error("❌ Screenshot failed")
                break
            
            # Create annotated version for debugging
            self.create_annotated_screenshot(screenshot)
            
            # Log what we found
            if self.ui_elements:
                logger.info("🔍 Detected UI elements:")
                for i, elem in enumerate(self.ui_elements[:5]):
                    logger.info(f"  {i+1}. {elem.type}: '{elem.text}' (conf: {elem.confidence:.2f})")
            else:
                logger.info("🔍 No UI elements detected")
            
            # Use AI to decide next action
            decision = self.ai_decide_next_action(goal)
            
            # Execute the action
            success = self.execute_ui_action(decision)
            
            if success:
                logger.info("✅ Action completed successfully")
                
                # Check if goal is achieved
                if self.check_goal_completion(goal):
                    logger.info("🎉 Goal achieved!")
                    return True
                    
                time.sleep(1)  # Wait for UI to update
            else:
                logger.warning("⚠️ Action failed")
                time.sleep(0.5)
        
        logger.info("⚠️ Max steps reached")
        return False
    
    def check_goal_completion(self, goal: str) -> bool:
        """Check if goal has been completed based on current UI state"""
        goal_lower = goal.lower()
        
        # Simple completion checks based on context and elements
        if "starred" in goal_lower and any("starred" in elem.text.lower() for elem in self.ui_elements):
            return self.current_context == "github_web"
        
        if "download" in goal_lower and any("download" in elem.text.lower() for elem in self.ui_elements):
            return True
        
        return False

# Demo functions
async def github_starred_demo():
    """Demo: Navigate to GitHub starred repositories"""
    agent = VisualUIAgent()
    
    print("👁️ Visual GitHub Starred Repositories Demo")
    print("=" * 50)
    
    goal = "Go to GitHub and find my starred repositories"
    success = await agent.visual_navigate(goal)
    
    print(f"\nResult: {'🎉 Success' if success else '⚠️ Partial'}")

async def visual_interactive_mode():
    """Interactive mode with visual UI understanding"""
    agent = VisualUIAgent()
    
    print("👁️ Visual UI Agent - Interactive Mode")
    print("=" * 45)
    print("Human-like UI understanding and navigation")
    print("\nExamples:")
    print("  • 'Go to my starred repositories on GitHub'")
    print("  • 'Find my first repository and download it'")
    print("  • 'Navigate to the settings tab'")
    print("  • 'Click on the search button and type python'")
    print()
    
    while True:
        try:
            goal = input("👁️ Visual goal: ").strip()
            
            if goal.lower() in ['quit', 'exit', 'q']:
                break
            
            if goal:
                print(f"\n🚀 Working on: {goal}")
                start_time = time.time()
                
                success = await agent.visual_navigate(goal)
                
                elapsed = time.time() - start_time
                print(f"{'🎉 Success' if success else '⚠️ Partial'} in {elapsed:.1f}s")
                print("\n" + "="*50 + "\n")
                
        except KeyboardInterrupt:
            print("\n👋 Visual navigation complete!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

async def main():
    print("👁️ Visual UI Agent")
    print("Human-like UI understanding and navigation")
    print("=" * 50)
    
    print("Choose mode:")
    print("1. GitHub starred repositories demo")
    print("2. Visual interactive navigation")
    
    choice = input("Choice (1-2): ").strip()
    
    if choice == "2":
        await visual_interactive_mode()
    else:
        await github_starred_demo()

if __name__ == "__main__":
    asyncio.run(main())
