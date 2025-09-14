#!/usr/bin/env python3
"""
Enhanced Web Automation Agent
Handles complex web navigation, form filling, and data extraction
"""

import asyncio
import time
import subprocess
import logging
import os
import json
from PIL import Image
import pytesseract
import cv2
import numpy as np
from dataclasses import dataclass
from typing import List, Optional, Tuple

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class WebElement:
    """Represents a web element found on screen"""
    text: str
    position: Tuple[int, int]
    confidence: float
    element_type: str  # button, link, input, etc.

@dataclass 
class PageData:
    """Data extracted from a web page"""
    title: str
    links: List[str]
    buttons: List[str]
    text_content: List[str]
    forms: List[dict]

class WebAutomationAgent:
    """Enhanced agent for complex web automation tasks"""
    
    def __init__(self):
        self.screenshot_dir = "/Users/khosilmurod/Desktop/web_automation_screenshots"
        os.makedirs(self.screenshot_dir, exist_ok=True)
        self.step_counter = 0
        self.page_history = []
        logger.info("🕸️ WebAutomationAgent initialized")
    
    def take_screenshot(self, name="step"):
        """Take screenshot and return path"""
        self.step_counter += 1
        screenshot_path = f"{self.screenshot_dir}/{name}_{self.step_counter:03d}.png"
        
        result = subprocess.run([
            "screencapture", "-x", screenshot_path
        ], capture_output=True)
        
        if result.returncode == 0:
            logger.info(f"📸 Screenshot: {os.path.basename(screenshot_path)}")
            return screenshot_path
        return None
    
    def analyze_page(self, screenshot_path) -> PageData:
        """Analyze page content using OCR and image processing"""
        try:
            img = Image.open(screenshot_path)
            img_np = np.array(img)
            gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
            
            # Extract all text
            screen_text = pytesseract.image_to_string(gray)
            lines = [line.strip() for line in screen_text.split('\n') if line.strip()]
            
            # Detect clickable elements using OCR data
            data = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DICT)
            elements = self._extract_elements(data)
            
            # Identify different types of content
            buttons = self._identify_buttons(lines, elements)
            links = self._identify_links(lines, elements)
            
            page_data = PageData(
                title=self._extract_title(lines),
                links=links,
                buttons=buttons,
                text_content=lines,
                forms=[]
            )
            
            logger.info(f"📊 Page analysis: {len(buttons)} buttons, {len(links)} links")
            return page_data
            
        except Exception as e:
            logger.error(f"❌ Page analysis failed: {e}")
            return PageData("", [], [], [], [])
    
    def _extract_elements(self, ocr_data) -> List[WebElement]:
        """Extract web elements from OCR data"""
        elements = []
        n_boxes = len(ocr_data['text'])
        
        for i in range(n_boxes):
            text = ocr_data['text'][i].strip()
            if text and len(text) > 1:
                x = ocr_data['left'][i]
                y = ocr_data['top'][i] 
                w = ocr_data['width'][i]
                h = ocr_data['height'][i]
                conf = float(ocr_data['conf'][i])
                
                if conf > 30:  # Minimum confidence threshold
                    center_x = x + w // 2
                    center_y = y + h // 2
                    
                    element = WebElement(
                        text=text,
                        position=(center_x, center_y),
                        confidence=conf,
                        element_type=self._classify_element(text)
                    )
                    elements.append(element)
        
        return elements
    
    def _classify_element(self, text: str) -> str:
        """Classify element type based on text content"""
        text_lower = text.lower()
        
        # Button indicators
        if any(word in text_lower for word in ['sign', 'login', 'submit', 'search', 'create', 'new', 'delete', 'edit', 'save']):
            return "button"
        
        # Link indicators
        if any(word in text_lower for word in ['repository', 'repositories', 'repo', 'profile', 'settings', 'about']):
            return "link"
        
        # Form field indicators
        if any(word in text_lower for word in ['username', 'password', 'email', 'search']):
            return "input"
        
        return "text"
    
    def _identify_buttons(self, lines: List[str], elements: List[WebElement]) -> List[str]:
        """Identify button text from page content"""
        buttons = []
        button_keywords = ['Sign in', 'Sign up', 'Search', 'Create', 'New', 'Repositories', 'Profile', 'Settings']
        
        for line in lines:
            if any(keyword.lower() in line.lower() for keyword in button_keywords):
                buttons.append(line)
        
        return buttons
    
    def _identify_links(self, lines: List[str], elements: List[WebElement]) -> List[str]:
        """Identify links from page content"""
        links = []
        for element in elements:
            if element.element_type == "link":
                links.append(element.text)
        return links
    
    def _extract_title(self, lines: List[str]) -> str:
        """Extract page title"""
        if lines:
            return lines[0]  # First line is often the title
        return "Unknown"
    
    def find_element_by_text(self, text: str, screenshot_path: str) -> Optional[Tuple[int, int]]:
        """Find element position by text content"""
        try:
            img = Image.open(screenshot_path)
            img_np = np.array(img)
            gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
            
            data = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DICT)
            n_boxes = len(data['text'])
            
            for i in range(n_boxes):
                if text.lower() in data['text'][i].lower():
                    x = data['left'][i]
                    y = data['top'][i]
                    w = data['width'][i]
                    h = data['height'][i]
                    
                    # Return center coordinates
                    center_x = x + w // 2
                    center_y = y + h // 2
                    
                    logger.info(f"🎯 Found '{text}' at ({center_x}, {center_y})")
                    return (center_x, center_y)
            
            logger.warning(f"❌ Could not find text: '{text}'")
            return None
            
        except Exception as e:
            logger.error(f"❌ Element search failed: {e}")
            return None
    
    def click_at_position(self, x: int, y: int) -> bool:
        """Click at specific coordinates"""
        script = f'''
        tell application "System Events"
            click at {{{x}, {y}}}
        end tell
        '''
        
        result = subprocess.run([
            "osascript", "-e", script
        ], capture_output=True)
        
        if result.returncode == 0:
            logger.info(f"🖱️ Clicked at ({x}, {y})")
            return True
        else:
            logger.error(f"❌ Click failed at ({x}, {y})")
            return False
    
    def type_text(self, text: str) -> bool:
        """Type text with proper escaping"""
        # Escape special characters for AppleScript
        escaped_text = text.replace('"', '\\"').replace("'", "\\'")
        
        script = f'''
        tell application "System Events"
            keystroke "{escaped_text}"
        end tell
        '''
        
        result = subprocess.run([
            "osascript", "-e", script
        ], capture_output=True)
        
        if result.returncode == 0:
            logger.info(f"⌨️ Typed: {text}")
            return True
        else:
            logger.error(f"❌ Failed to type: {text}")
            return False
    
    def press_key(self, key: str) -> bool:
        """Press a keyboard key"""
        script = f'''
        tell application "System Events"
            key code {self._get_key_code(key)}
        end tell
        '''
        
        result = subprocess.run([
            "osascript", "-e", script
        ], capture_output=True)
        
        return result.returncode == 0
    
    def _get_key_code(self, key: str) -> str:
        """Convert key name to macOS key code"""
        key_codes = {
            "return": "36",
            "enter": "36", 
            "tab": "48",
            "space": "49",
            "escape": "53",
            "delete": "51",
            "cmd": "55"
        }
        return key_codes.get(key.lower(), "36")  # Default to return
    
    def scroll_page(self, direction="down", amount=3) -> bool:
        """Scroll the page"""
        scroll_value = -amount if direction == "down" else amount
        
        script = f'''
        tell application "System Events"
            scroll (mouse location) by {scroll_value}
        end tell
        '''
        
        result = subprocess.run([
            "osascript", "-e", script
        ], capture_output=True)
        
        if result.returncode == 0:
            logger.info(f"📜 Scrolled {direction}")
            return True
        return False
    
    def wait_for_page_load(self, timeout=10) -> bool:
        """Wait for page to load by checking for changes"""
        initial_screenshot = self.take_screenshot("wait_initial")
        
        for i in range(timeout):
            time.sleep(1)
            current_screenshot = self.take_screenshot("wait_current")
            
            # Simple check - if screenshots are different, page might have loaded
            # In a more sophisticated version, we'd check for specific elements
            if self._screenshots_different(initial_screenshot, current_screenshot):
                logger.info("📄 Page appears to have loaded")
                return True
        
        logger.warning("⏰ Page load timeout")
        return False
    
    def _screenshots_different(self, path1: str, path2: str) -> bool:
        """Check if two screenshots are significantly different"""
        try:
            img1 = cv2.imread(path1, cv2.IMREAD_GRAYSCALE)
            img2 = cv2.imread(path2, cv2.IMREAD_GRAYSCALE)
            
            if img1 is None or img2 is None:
                return False
            
            # Calculate difference
            diff = cv2.absdiff(img1, img2)
            diff_percentage = np.sum(diff) / (img1.shape[0] * img1.shape[1] * 255) * 100
            
            return diff_percentage > 5  # 5% difference threshold
            
        except Exception as e:
            logger.error(f"❌ Screenshot comparison failed: {e}")
            return False
    
    def extract_repository_names(self, screenshot_path: str) -> List[str]:
        """Extract GitHub repository names from the current page"""
        try:
            img = Image.open(screenshot_path)
            img_np = np.array(img)
            gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
            
            # Extract text
            text = pytesseract.image_to_string(gray)
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            
            repo_names = []
            
            # Look for repository patterns
            for line in lines:
                # GitHub repo names are often in format "username/reponame" or just "reponame"
                if '/' in line and len(line.split('/')) == 2:
                    # Format: username/reponame
                    repo_names.append(line.strip())
                elif line.endswith('.git') or line.startswith('github.com'):
                    continue  # Skip these
                elif len(line) > 2 and len(line) < 50 and not any(char in line for char in ['@', 'http', 'www']):
                    # Potential repository name
                    repo_names.append(line.strip())
            
            # Remove duplicates and filter
            repo_names = list(set(repo_names))
            repo_names = [name for name in repo_names if len(name) > 1]
            
            logger.info(f"📚 Found {len(repo_names)} potential repositories")
            return repo_names
            
        except Exception as e:
            logger.error(f"❌ Repository extraction failed: {e}")
            return []
    
    def save_repositories_to_file(self, repo_names: List[str], file_path: str) -> bool:
        """Save repository names to a text file"""
        try:
            with open(file_path, 'w') as f:
                f.write("My GitHub Repositories\n")
                f.write("=" * 25 + "\n\n")
                
                for i, repo in enumerate(repo_names, 1):
                    f.write(f"{i:2d}. {repo}\n")
                
                f.write(f"\nTotal repositories: {len(repo_names)}\n")
                f.write(f"Generated on: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            
            logger.info(f"💾 Saved {len(repo_names)} repositories to {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to save file: {e}")
            return False
    
    async def act(self, instruction: str) -> bool:
        """Execute complex web automation instruction"""
        logger.info(f"🤖 Executing: {instruction}")
        
        # Take before screenshot
        before_screenshot = self.take_screenshot("before")
        
        instruction_lower = instruction.lower()
        
        if "open chrome" in instruction_lower:
            success = self.open_application("Google Chrome")
            
        elif "go to github" in instruction_lower:
            success = await self.navigate_to_github()
            
        elif "go to my repos" in instruction_lower or "repositories" in instruction_lower:
            success = await self.navigate_to_repositories()
            
        elif "extract repo names" in instruction_lower or "get repo names" in instruction_lower:
            success = await self.extract_and_save_repos()
            
        elif "click" in instruction_lower:
            # Extract what to click
            click_target = instruction_lower.replace("click", "").strip()
            success = await self.click_element_by_text(click_target)
            
        elif "type" in instruction_lower:
            # Extract text to type
            if "type '" in instruction:
                start = instruction.find("type '") + 6
                end = instruction.find("'", start)
                text = instruction[start:end]
                success = self.type_text(text)
            else:
                success = False
                
        elif "scroll" in instruction_lower:
            direction = "down" if "down" in instruction_lower else "up"
            success = self.scroll_page(direction)
            
        elif "wait" in instruction_lower:
            time.sleep(2)  # Default wait
            success = True
            
        else:
            logger.warning(f"❓ Unknown instruction: {instruction}")
            success = False
        
        # Take after screenshot
        time.sleep(1)
        after_screenshot = self.take_screenshot("after")
        
        # Analyze the result
        if after_screenshot:
            page_data = self.analyze_page(after_screenshot)
            self.page_history.append(page_data)
        
        return success
    
    def open_application(self, app_name: str) -> bool:
        """Open an application"""
        script = f'''
        tell application "{app_name}"
            activate
        end tell
        '''
        
        result = subprocess.run([
            "osascript", "-e", script
        ], capture_output=True)
        
        if result.returncode == 0:
            logger.info(f"🚀 Opened {app_name}")
            time.sleep(3)  # Wait for app to load
            return True
        else:
            logger.error(f"❌ Failed to open {app_name}")
            return False
    
    async def navigate_to_github(self) -> bool:
        """Navigate to GitHub in the current browser"""
        # Focus address bar
        script = '''
        tell application "System Events"
            keystroke "l" using {command down}
        end tell
        '''
        subprocess.run(["osascript", "-e", script])
        time.sleep(0.5)
        
        # Type GitHub URL
        self.type_text("github.com")
        time.sleep(0.5)
        
        # Press Enter
        self.press_key("return")
        
        # Wait for page to load
        time.sleep(3)
        
        logger.info("🌐 Navigated to GitHub")
        return True
    
    async def navigate_to_repositories(self) -> bool:
        """Navigate to the repositories page"""
        screenshot = self.take_screenshot("looking_for_repos")
        
        # Look for repositories link/button
        repo_position = self.find_element_by_text("Repositories", screenshot)
        if not repo_position:
            repo_position = self.find_element_by_text("Your repositories", screenshot)
        if not repo_position:
            repo_position = self.find_element_by_text("repos", screenshot)
        
        if repo_position:
            self.click_at_position(repo_position[0], repo_position[1])
            time.sleep(3)  # Wait for page load
            logger.info("📚 Clicked on repositories")
            return True
        else:
            logger.error("❌ Could not find repositories link")
            return False
    
    async def click_element_by_text(self, text: str) -> bool:
        """Click an element by its text content"""
        screenshot = self.take_screenshot("searching_element")
        position = self.find_element_by_text(text, screenshot)
        
        if position:
            return self.click_at_position(position[0], position[1])
        return False
    
    async def extract_and_save_repos(self) -> bool:
        """Extract repository names and save to file"""
        screenshot = self.take_screenshot("extracting_repos")
        repo_names = self.extract_repository_names(screenshot)
        
        if repo_names:
            file_path = "/Users/khosilmurod/Desktop/my_repos.txt"
            return self.save_repositories_to_file(repo_names, file_path)
        else:
            logger.warning("❌ No repositories found to save")
            return False

# Example usage and test functions
async def test_github_repo_extraction():
    """Test the complete GitHub repository extraction workflow"""
    agent = WebAutomationAgent()
    
    print("🧪 Testing GitHub Repository Extraction")
    print("=" * 45)
    
    try:
        # Step 1: Open Chrome
        print("1️⃣ Opening Chrome...")
        await agent.act("open chrome")
        
        # Step 2: Navigate to GitHub
        print("2️⃣ Going to GitHub...")
        await agent.act("go to github")
        
        # Step 3: Go to repositories (may need to sign in first)
        print("3️⃣ Looking for repositories...")
        await agent.act("go to my repos")
        
        # Step 4: Extract and save repo names
        print("4️⃣ Extracting repository names...")
        await agent.act("extract repo names")
        
        print("✅ Task completed!")
        print("📄 Check my_repos.txt on your Desktop")
        
    except Exception as e:
        print(f"❌ Error: {e}")

async def interactive_web_automation():
    """Interactive web automation mode"""
    agent = WebAutomationAgent()
    
    print("🕸️ Interactive Web Automation Agent")
    print("=" * 40)
    print("Commands you can use:")
    print("  • 'open chrome' - Open Chrome browser")
    print("  • 'go to github' - Navigate to GitHub")
    print("  • 'go to my repos' - Go to repositories page")
    print("  • 'click <text>' - Click on element with text")
    print("  • 'type <text>' - Type text")
    print("  • 'scroll up/down' - Scroll page")
    print("  • 'extract repo names' - Extract and save repositories")
    print("  • 'quit' - Exit")
    print()
    
    while True:
        try:
            instruction = input("🤖 Enter command: ").strip()
            
            if instruction.lower() in ['quit', 'exit', 'q']:
                break
            
            if instruction:
                success = await agent.act(instruction)
                print(f"Result: {'✅ Success' if success else '❌ Failed'}")
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print("👋 Goodbye!")

async def main():
    print("🤖 Web Automation Agent")
    print("Advanced web navigation and data extraction")
    print("=" * 50)
    
    choice = input("Choose mode:\n1. Test GitHub repo extraction\n2. Interactive mode\nEnter choice (1-2): ")
    
    if choice == "2":
        await interactive_web_automation()
    else:
        await test_github_repo_extraction()

if __name__ == "__main__":
    asyncio.run(main())
