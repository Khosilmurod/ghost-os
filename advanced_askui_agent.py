#!/usr/bin/env python3
"""
Advanced AskUI Agent with Web Navigation and Data Extraction
Handles complex tasks like GitHub repository extraction
"""

import asyncio
import time
import subprocess
import logging
import os
import re
from PIL import Image
import pytesseract
import cv2
import numpy as np
from typing import List, Optional, Tuple, Dict

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

class AdvancedVisionAgent:
    """
    Advanced AskUI-style agent for complex web automation
    Can navigate websites, extract data, and perform multi-step tasks
    """
    
    def __init__(self):
        self.screenshot_dir = "/Users/khosilmurod/Desktop/web_screenshots"
        os.makedirs(self.screenshot_dir, exist_ok=True)
        self.step_counter = 0
        logger.info("🚀 Advanced Vision Agent initialized")
    
    def take_screenshot(self, name="step") -> str:
        """Take screenshot and return path"""
        self.step_counter += 1
        screenshot_path = f"{self.screenshot_dir}/{name}_{self.step_counter:03d}.png"
        
        result = subprocess.run([
            "screencapture", "-x", screenshot_path
        ], capture_output=True)
        
        if result.returncode == 0:
            logger.info(f"📸 Screenshot saved: {os.path.basename(screenshot_path)}")
            return screenshot_path
        else:
            logger.error("❌ Screenshot failed")
            return ""
    
    def find_text_position(self, text: str, screenshot_path: str) -> Optional[Tuple[int, int]]:
        """Find position of text on screen using OCR"""
        if not screenshot_path or not os.path.exists(screenshot_path):
            return None
            
        try:
            img = Image.open(screenshot_path)
            img_np = np.array(img)
            gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
            
            # Get OCR data with bounding boxes
            data = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DICT)
            
            for i, word in enumerate(data['text']):
                if text.lower() in word.lower() and data['conf'][i] > 30:
                    x = data['left'][i] + data['width'][i] // 2
                    y = data['top'][i] + data['height'][i] // 2
                    logger.info(f"🎯 Found '{text}' at ({x}, {y})")
                    return (x, y)
            
            # Try partial matches
            for i, word in enumerate(data['text']):
                if word.lower().startswith(text.lower()[:3]) and len(text) > 3:
                    x = data['left'][i] + data['width'][i] // 2
                    y = data['top'][i] + data['height'][i] // 2
                    logger.info(f"🎯 Found partial match '{word}' for '{text}' at ({x}, {y})")
                    return (x, y)
            
            logger.warning(f"❌ Text '{text}' not found on screen")
            return None
            
        except Exception as e:
            logger.error(f"❌ Text search failed: {e}")
            return None
    
    def click_at(self, x: int, y: int) -> bool:
        """Click at specific coordinates"""
        script = f'''
        tell application "System Events"
            click at {{{x}, {y}}}
        end tell
        '''
        
        result = subprocess.run(["osascript", "-e", script], capture_output=True)
        if result.returncode == 0:
            logger.info(f"🖱️ Clicked at ({x}, {y})")
            return True
        return False
    
    def type_text(self, text: str) -> bool:
        """Type text using AppleScript"""
        # Escape special characters
        escaped_text = text.replace('\\', '\\\\').replace('"', '\\"')
        
        script = f'''
        tell application "System Events"
            keystroke "{escaped_text}"
        end tell
        '''
        
        result = subprocess.run(["osascript", "-e", script], capture_output=True)
        if result.returncode == 0:
            logger.info(f"⌨️ Typed: {text}")
            return True
        return False
    
    def press_keys(self, keys: str) -> bool:
        """Press keyboard keys or combinations"""
        key_mappings = {
            "cmd+l": 'keystroke "l" using {command down}',
            "cmd+t": 'keystroke "t" using {command down}',
            "cmd+w": 'keystroke "w" using {command down}',
            "cmd+r": 'keystroke "r" using {command down}',
            "enter": 'key code 36',
            "return": 'key code 36',
            "tab": 'key code 48',
            "escape": 'key code 53'
        }
        
        apple_script_cmd = key_mappings.get(keys.lower(), f'keystroke "{keys}"')
        
        script = f'''
        tell application "System Events"
            {apple_script_cmd}
        end tell
        '''
        
        result = subprocess.run(["osascript", "-e", script], capture_output=True)
        if result.returncode == 0:
            logger.info(f"⌨️ Pressed: {keys}")
            return True
        return False
    
    def scroll(self, direction: str = "down", amount: int = 5) -> bool:
        """Scroll the page"""
        scroll_amount = -amount if direction == "down" else amount
        
        script = f'''
        tell application "System Events"
            scroll (first window of (first application process whose frontmost is true)) by {scroll_amount}
        end tell
        '''
        
        result = subprocess.run(["osascript", "-e", script], capture_output=True)
        if result.returncode == 0:
            logger.info(f"📜 Scrolled {direction}")
            return True
        return False
    
    def open_application(self, app_name: str) -> bool:
        """Open an application"""
        script = f'''
        tell application "{app_name}"
            activate
        end tell
        '''
        
        result = subprocess.run(["osascript", "-e", script], capture_output=True)
        if result.returncode == 0:
            logger.info(f"🚀 Opened {app_name}")
            time.sleep(3)  # Wait for app to fully load
            return True
        return False
    
    def extract_github_repositories(self, screenshot_path: str) -> List[str]:
        """Extract GitHub repository names from current page"""
        if not screenshot_path or not os.path.exists(screenshot_path):
            return []
            
        try:
            img = Image.open(screenshot_path)
            img_np = np.array(img)
            gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
            
            # Extract all text
            text = pytesseract.image_to_string(gray)
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            
            repositories = []
            
            # Pattern 1: Look for "username/reponame" format
            for line in lines:
                if '/' in line and len(line.split('/')) == 2:
                    parts = line.split('/')
                    if len(parts[1]) > 1 and not any(char in line for char in ['@', 'http', '.com']):
                        repositories.append(line.strip())
            
            # Pattern 2: Look for repository-like names (single words)
            repo_indicators = ['Public', 'Private', 'Fork', 'Updated', 'Created']
            potential_repos = []
            
            for i, line in enumerate(lines):
                # If line contains repo indicators, next few lines might be repo names
                if any(indicator in line for indicator in repo_indicators):
                    for j in range(max(0, i-2), min(len(lines), i+3)):
                        candidate = lines[j].strip()
                        if (len(candidate) > 2 and len(candidate) < 60 and 
                            not any(char in candidate for char in ['@', 'http', 'www', '.com']) and
                            not any(word in candidate.lower() for word in ['updated', 'created', 'public', 'private', 'fork', 'star'])):
                            potential_repos.append(candidate)
            
            # Combine and deduplicate
            all_repos = list(set(repositories + potential_repos))
            
            # Filter out obvious non-repository names
            filtered_repos = []
            for repo in all_repos:
                if (len(repo) > 1 and 
                    not repo.isdigit() and 
                    not repo.startswith(('http', 'www', '@')) and
                    len(repo.split()) <= 3):  # Repository names are usually short
                    filtered_repos.append(repo)
            
            logger.info(f"📚 Found {len(filtered_repos)} potential repositories")
            return filtered_repos
            
        except Exception as e:
            logger.error(f"❌ Repository extraction failed: {e}")
            return []
    
    def save_to_file(self, content: List[str], filename: str, title: str = "Data") -> bool:
        """Save list content to a file"""
        try:
            filepath = f"/Users/khosilmurod/Desktop/{filename}"
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"{title}\n")
                f.write("=" * len(title) + "\n\n")
                
                for i, item in enumerate(content, 1):
                    f.write(f"{i:3d}. {item}\n")
                
                f.write(f"\nTotal items: {len(content)}\n")
                f.write(f"Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            
            logger.info(f"💾 Saved {len(content)} items to {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to save file: {e}")
            return False
    
    async def act(self, instruction: str) -> bool:
        """
        Execute natural language instruction
        Supports complex multi-step tasks
        """
        logger.info(f"🤖 Executing: {instruction}")
        
        # Take screenshot before action
        before_screenshot = self.take_screenshot("before")
        
        instruction_lower = instruction.lower()
        
        try:
            # Application opening
            if "open chrome" in instruction_lower:
                success = self.open_application("Google Chrome")
                
            elif "open safari" in instruction_lower:
                success = self.open_application("Safari")
                
            # Navigation commands
            elif "go to github" in instruction_lower or "navigate to github" in instruction_lower:
                success = await self._navigate_to_github()
                
            elif "go to my repos" in instruction_lower or "my repositories" in instruction_lower:
                success = await self._navigate_to_repos()
                
            # Clicking commands
            elif "click" in instruction_lower:
                # Extract what to click on
                click_target = re.sub(r'.*click\s+(?:on\s+)?', '', instruction_lower).strip()
                success = await self._click_on_text(click_target, before_screenshot)
                
            # Text input
            elif "type" in instruction_lower:
                # Extract text to type
                if "'" in instruction:
                    text = instruction.split("'")[1]
                elif '"' in instruction:
                    text = instruction.split('"')[1]
                else:
                    text = instruction.replace("type", "").strip()
                success = self.type_text(text)
                
            # Key presses
            elif "press" in instruction_lower:
                keys = instruction_lower.replace("press", "").strip()
                success = self.press_keys(keys)
                
            # Scrolling
            elif "scroll" in instruction_lower:
                direction = "down" if "down" in instruction_lower else ("up" if "up" in instruction_lower else "down")
                success = self.scroll(direction)
                
            # Data extraction
            elif "extract" in instruction_lower and "repo" in instruction_lower:
                success = await self._extract_and_save_repos()
                
            # Waiting
            elif "wait" in instruction_lower:
                # Extract wait time if specified
                wait_time = 2  # default
                numbers = re.findall(r'\d+', instruction)
                if numbers:
                    wait_time = int(numbers[0])
                
                logger.info(f"⏰ Waiting {wait_time} seconds...")
                time.sleep(wait_time)
                success = True
                
            else:
                logger.warning(f"❓ Unknown instruction: {instruction}")
                success = False
            
            # Take screenshot after action
            time.sleep(1)  # Brief pause to let UI update
            after_screenshot = self.take_screenshot("after")
            
            return success
            
        except Exception as e:
            logger.error(f"❌ Error executing instruction: {e}")
            return False
    
    async def _navigate_to_github(self) -> bool:
        """Navigate to GitHub"""
        # Focus address bar
        if self.press_keys("cmd+l"):
            time.sleep(0.5)
            if self.type_text("github.com"):
                time.sleep(0.5)
                if self.press_keys("enter"):
                    time.sleep(3)  # Wait for page load
                    logger.info("🌐 Navigated to GitHub")
                    return True
        return False
    
    async def _navigate_to_repos(self) -> bool:
        """Navigate to repositories page"""
        screenshot = self.take_screenshot("looking_for_repos")
        
        # Try different possible text for repositories link
        repo_texts = ["Repositories", "Your repositories", "Repos", "repositories"]
        
        for repo_text in repo_texts:
            position = self.find_text_position(repo_text, screenshot)
            if position:
                if self.click_at(position[0], position[1]):
                    time.sleep(3)  # Wait for page load
                    logger.info(f"📚 Clicked on '{repo_text}'")
                    return True
        
        logger.error("❌ Could not find repositories link")
        return False
    
    async def _click_on_text(self, text: str, screenshot_path: str) -> bool:
        """Click on element containing specific text"""
        position = self.find_text_position(text, screenshot_path)
        if position:
            return self.click_at(position[0], position[1])
        
        # If not found, take new screenshot and try again
        new_screenshot = self.take_screenshot("searching_text")
        position = self.find_text_position(text, new_screenshot)
        if position:
            return self.click_at(position[0], position[1])
        
        return False
    
    async def _extract_and_save_repos(self) -> bool:
        """Extract repository names and save to file"""
        screenshot = self.take_screenshot("extracting_repos")
        repo_names = self.extract_github_repositories(screenshot)
        
        if repo_names:
            return self.save_to_file(repo_names, "my_repos.txt", "My GitHub Repositories")
        else:
            logger.warning("❌ No repositories found to extract")
            return False

# Task execution functions
async def github_repo_task():
    """Execute the complete GitHub repository extraction task"""
    agent = AdvancedVisionAgent()
    
    print("🎯 GitHub Repository Extraction Task")
    print("=" * 40)
    
    steps = [
        ("Opening Chrome", "open chrome"),
        ("Going to GitHub", "go to github"),
        ("Finding repositories", "go to my repos"),
        ("Extracting repo names", "extract repo names")
    ]
    
    for step_name, instruction in steps:
        print(f"📋 {step_name}...")
        success = await agent.act(instruction)
        
        if success:
            print(f"   ✅ Success")
        else:
            print(f"   ❌ Failed")
            
        time.sleep(1)  # Brief pause between steps
    
    print("\n🎉 Task completed!")
    print("📄 Check 'my_repos.txt' on your Desktop")

async def interactive_mode():
    """Interactive mode for manual commands"""
    agent = AdvancedVisionAgent()
    
    print("🤖 Interactive Web Automation Mode")
    print("=" * 40)
    print("Available commands:")
    print("  • 'open chrome' - Open Chrome browser")
    print("  • 'go to github' - Navigate to GitHub")
    print("  • 'go to my repos' - Go to repositories page")  
    print("  • 'click <text>' - Click on text")
    print("  • 'type <text>' - Type text")
    print("  • 'press <keys>' - Press keys (e.g., 'cmd+l', 'enter')")
    print("  • 'scroll up/down' - Scroll page")
    print("  • 'extract repo names' - Extract and save repositories")
    print("  • 'wait <seconds>' - Wait for specified time")
    print("  • 'quit' - Exit")
    print()
    
    while True:
        try:
            command = input("🤖 Command: ").strip()
            
            if command.lower() in ['quit', 'exit', 'q']:
                break
                
            if command:
                success = await agent.act(command)
                print(f"Result: {'✅ Success' if success else '❌ Failed'}")
                
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

async def main():
    print("🚀 Advanced AskUI Web Automation Agent")
    print("Complex web navigation and data extraction")
    print("=" * 50)
    
    print("Choose mode:")
    print("1. Run GitHub repo extraction task")
    print("2. Interactive command mode")
    
    choice = input("Enter choice (1-2): ").strip()
    
    if choice == "2":
        await interactive_mode()
    else:
        await github_repo_task()

if __name__ == "__main__":
    asyncio.run(main())
