#!/usr/bin/env python3
"""
Smart Web Agent with Context Awareness
Properly handles browser focus and understands different contexts
"""

import asyncio
import time
import subprocess
import logging
import os
import re
import json
from PIL import Image
import pytesseract
import cv2
import numpy as np
from typing import List, Optional, Tuple, Dict, Any
from anthropic import Anthropic

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

class SmartWebAgent:
    """
    Context-aware web agent that properly manages browser focus
    and distinguishes between different application contexts
    """
    
    def __init__(self):
        self.screenshot_dir = "/Users/khosilmurod/Desktop/web_screenshots"
        os.makedirs(self.screenshot_dir, exist_ok=True)
        self.step_counter = 0
        self.current_context = "unknown"
        self.browser_app = "Google Chrome"  # Default browser
        
        # Initialize Anthropic client
        api_key = os.getenv('ANTHROPIC_API_KEY', '')
        if api_key:
            self.client = Anthropic(api_key=api_key)
            logger.info("🧠 Smart Web Agent initialized with AI")
        else:
            self.client = None
            logger.warning("⚠️ No API key found, running in basic mode")
    
    def ensure_browser_focus(self) -> bool:
        """Ensure the web browser is focused and active"""
        try:
            # First, try to activate the browser
            script = f'''
            tell application "{self.browser_app}"
                activate
                delay 1
            end tell
            '''
            
            result = subprocess.run(["osascript", "-e", script], capture_output=True)
            
            if result.returncode == 0:
                logger.info(f"🌐 {self.browser_app} activated")
                time.sleep(1)  # Give browser time to focus
                return True
            else:
                # Try opening browser if it's not running
                logger.info(f"🚀 Opening {self.browser_app}")
                open_script = f'''
                tell application "{self.browser_app}"
                    activate
                    make new window
                end tell
                '''
                result = subprocess.run(["osascript", "-e", open_script], capture_output=True)
                time.sleep(3)
                return result.returncode == 0
                
        except Exception as e:
            logger.error(f"❌ Failed to focus browser: {e}")
            return False
    
    def detect_current_context(self, screenshot_path: str) -> str:
        """Detect what application/context we're currently looking at"""
        if not screenshot_path or not os.path.exists(screenshot_path):
            return "unknown"
        
        try:
            img = Image.open(screenshot_path)
            img_np = np.array(img)
            gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
            
            # Extract text for context analysis
            text = pytesseract.image_to_string(gray).lower()
            
            # Context detection patterns
            if any(pattern in text for pattern in ['visual studio', 'vscode', 'explorer', '__pycache__', '.venv']):
                return "vscode"
            elif any(pattern in text for pattern in ['github.com', 'sign in to github', 'repositories', 'pull requests']):
                return "github_web"
            elif any(pattern in text for pattern in ['instagram.com', 'instagram', 'stories', 'reels']):
                return "instagram_web"
            elif any(pattern in text for pattern in ['google.com', 'search', 'chrome', 'safari']):
                return "browser_homepage"
            elif any(pattern in text for pattern in ['http', 'www', '.com']):
                return "web_browser"
            else:
                return "unknown"
                
        except Exception as e:
            logger.error(f"❌ Context detection failed: {e}")
            return "unknown"
    
    def take_screenshot(self, name="step") -> str:
        """Take screenshot with context awareness"""
        self.step_counter += 1
        screenshot_path = f"{self.screenshot_dir}/{name}_{self.step_counter:03d}.png"
        
        result = subprocess.run([
            "screencapture", "-x", screenshot_path
        ], capture_output=True)
        
        if result.returncode == 0:
            # Detect context immediately after screenshot
            self.current_context = self.detect_current_context(screenshot_path)
            logger.info(f"📸 Screenshot saved: {os.path.basename(screenshot_path)} (Context: {self.current_context})")
            return screenshot_path
        else:
            logger.error("❌ Screenshot failed")
            return ""
    
    def navigate_to_url(self, url: str) -> bool:
        """Navigate to URL with proper browser handling"""
        # Ensure browser is focused first
        if not self.ensure_browser_focus():
            return False
        
        time.sleep(1)  # Wait for focus
        
        # Navigate to URL
        script = f'''
        tell application "{self.browser_app}"
            activate
            if (count of windows) = 0 then
                make new window
            end if
            set URL of active tab of front window to "{url}"
        end tell
        '''
        
        result = subprocess.run(["osascript", "-e", script], capture_output=True)
        
        if result.returncode == 0:
            logger.info(f"🌐 Navigated to: {url}")
            time.sleep(3)  # Wait for page load
            return True
        return False
    
    def find_and_click_text(self, target_text: str, screenshot_path: str) -> bool:
        """Find and click on text with better accuracy"""
        if not screenshot_path or not os.path.exists(screenshot_path):
            return False
        
        try:
            img = Image.open(screenshot_path)
            img_np = np.array(img)
            gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
            
            # Get OCR data with positions
            data = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DICT)
            
            # Look for target text
            target_lower = target_text.lower()
            
            for i, text in enumerate(data['text']):
                if text.strip() and data['conf'][i] > 50:  # Higher confidence threshold
                    text_lower = text.strip().lower()
                    
                    # Exact match first
                    if target_lower == text_lower:
                        x = data['left'][i] + data['width'][i] // 2
                        y = data['top'][i] + data['height'][i] // 2
                        return self.click_at(x, y)
                    
                    # Partial match
                    if target_lower in text_lower or text_lower in target_lower:
                        x = data['left'][i] + data['width'][i] // 2
                        y = data['top'][i] + data['height'][i] // 2
                        return self.click_at(x, y)
            
            logger.warning(f"❌ Could not find text '{target_text}' on page")
            return False
            
        except Exception as e:
            logger.error(f"❌ Text finding failed: {e}")
            return False
    
    def click_at(self, x: int, y: int) -> bool:
        """Click at coordinates"""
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
    
    def scroll_page(self, direction: str = "down", amount: int = 5) -> bool:
        """Scroll the current page"""
        scroll_amount = -amount if direction == "down" else amount
        
        script = f'''
        tell application "System Events"
            tell process "{self.browser_app}"
                scroll (first window) by {scroll_amount}
            end tell
        end tell
        '''
        
        result = subprocess.run(["osascript", "-e", script], capture_output=True)
        if result.returncode == 0:
            logger.info(f"📜 Scrolled {direction}")
            return True
        return False
    
    def extract_repository_names(self, screenshot_path: str) -> List[str]:
        """Extract repository names from GitHub page"""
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
            
            # Pattern for username/reponame format
            repo_pattern = r'^[a-zA-Z0-9\-\.\_]+/[a-zA-Z0-9\-\.\_]+$'
            
            for line in lines:
                # Direct repo pattern match
                if re.match(repo_pattern, line) and len(line) < 100:
                    repositories.append(line)
                
                # Look for repo-like text near indicators
                words = line.split()
                for word in words:
                    if re.match(repo_pattern, word):
                        repositories.append(word)
            
            # Remove duplicates and filter
            unique_repos = []
            seen = set()
            for repo in repositories:
                if repo not in seen and len(repo) > 3:
                    unique_repos.append(repo)
                    seen.add(repo)
            
            logger.info(f"📚 Found {len(unique_repos)} repositories")
            return unique_repos
            
        except Exception as e:
            logger.error(f"❌ Repository extraction failed: {e}")
            return []
    
    def ai_analyze_and_decide(self, screenshot_path: str, goal: str) -> Dict[str, Any]:
        """Use AI to analyze page and decide next action"""
        if not self.client:
            # Fallback decision making without AI
            return self.fallback_decision(goal)
        
        try:
            img = Image.open(screenshot_path)
            img_np = np.array(img)
            gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
            text = pytesseract.image_to_string(gray)[:2000]  # Limit text
            
            prompt = f"""
            Analyze this web page and decide the best next action.
            
            CURRENT CONTEXT: {self.current_context}
            GOAL: {goal}
            
            PAGE TEXT (first 2000 chars):
            {text}
            
            Based on the context and goal, what should I do next?
            
            If context is "vscode" or shows VS Code content, I should:
            - Focus the web browser first
            - Navigate to the target website
            
            If context is "github_web" and goal involves repositories:
            - Look for "Repositories" or "Your repositories" link
            - Click on it to access repo list
            - Or extract repos if already on repo page
            
            If context is "browser_homepage" or "web_browser":
            - Navigate to the target website (github.com, instagram.com, etc.)
            
            Return JSON with:
            {{
                "action": "focus_browser|navigate|click|scroll|extract|wait",
                "target": "specific target or URL",
                "reasoning": "why this action",
                "confidence": 1-10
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
            logger.info(f"🧠 AI Decision: {decision['action']} -> {decision.get('target', 'N/A')}")
            logger.info(f"💭 Reasoning: {decision['reasoning']}")
            
            return decision
            
        except Exception as e:
            logger.error(f"❌ AI analysis failed: {e}")
            return self.fallback_decision(goal)
    
    def fallback_decision(self, goal: str) -> Dict[str, Any]:
        """Fallback decision making without AI"""
        goal_lower = goal.lower()
        
        # Context-based decisions
        if self.current_context == "vscode":
            return {
                "action": "focus_browser",
                "target": self.browser_app,
                "reasoning": "Currently in VS Code, need to focus browser first",
                "confidence": 9
            }
        
        if "github" in goal_lower and self.current_context != "github_web":
            return {
                "action": "navigate",
                "target": "https://github.com",
                "reasoning": "Goal mentions GitHub, navigate there",
                "confidence": 8
            }
        
        if "instagram" in goal_lower and self.current_context != "instagram_web":
            return {
                "action": "navigate",
                "target": "https://instagram.com",
                "reasoning": "Goal mentions Instagram, navigate there",
                "confidence": 8
            }
        
        return {
            "action": "wait",
            "target": "2",
            "reasoning": "Unclear next step, wait and reassess",
            "confidence": 3
        }
    
    def execute_action(self, decision: Dict[str, Any]) -> bool:
        """Execute the decided action"""
        action = decision.get('action', '').lower()
        target = decision.get('target', '')
        
        try:
            if action == 'focus_browser':
                return self.ensure_browser_focus()
            
            elif action == 'navigate':
                return self.navigate_to_url(target)
            
            elif action == 'click':
                screenshot = self.take_screenshot("click_target")
                return self.find_and_click_text(target, screenshot)
            
            elif action == 'scroll':
                direction = target if target in ['up', 'down'] else 'down'
                return self.scroll_page(direction)
            
            elif action == 'extract':
                screenshot = self.take_screenshot("extract_data")
                repos = self.extract_repository_names(screenshot)
                if repos:
                    return self.save_data(repos, "extracted_repositories.txt")
                return False
            
            elif action == 'wait':
                wait_time = int(target) if target.isdigit() else 2
                logger.info(f"⏰ Waiting {wait_time} seconds...")
                time.sleep(wait_time)
                return True
            
            else:
                logger.warning(f"❓ Unknown action: {action}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Action execution failed: {e}")
            return False
    
    def save_data(self, data: List[str], filename: str) -> bool:
        """Save extracted data to file"""
        try:
            filepath = f"/Users/khosilmurod/Desktop/{filename}"
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("Smart Web Agent Extraction\n")
                f.write("=" * 30 + "\n\n")
                
                for i, item in enumerate(data, 1):
                    f.write(f"{i:3d}. {item}\n")
                
                f.write(f"\nTotal: {len(data)} items\n")
                f.write(f"Time: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            
            logger.info(f"💾 Saved {len(data)} items to {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Save failed: {e}")
            return False
    
    async def smart_navigate(self, goal: str, max_steps: int = 8) -> bool:
        """Intelligently navigate to achieve a goal"""
        logger.info(f"🎯 Smart navigation goal: {goal}")
        
        for step in range(1, max_steps + 1):
            logger.info(f"\n🚀 STEP {step}/{max_steps}")
            logger.info("=" * 50)
            
            # Take screenshot and detect context
            screenshot = self.take_screenshot(f"step_{step}")
            if not screenshot:
                logger.error("❌ Screenshot failed")
                break
            
            # If we're in VS Code, focus browser first
            if self.current_context == "vscode":
                logger.info("📱 Detected VS Code, focusing browser...")
                if not self.ensure_browser_focus():
                    logger.error("❌ Could not focus browser")
                    break
                
                time.sleep(2)
                screenshot = self.take_screenshot(f"step_{step}_browser")
                if not screenshot:
                    break
            
            # Analyze and decide
            decision = self.ai_analyze_and_decide(screenshot, goal)
            
            # Execute action
            logger.info("⚡ Executing action...")
            success = self.execute_action(decision)
            
            if success:
                logger.info("✅ Action completed successfully")
                
                # Wait for page to update
                time.sleep(2)
                
                # Check if goal is achieved
                if self.check_goal_completion(goal):
                    logger.info("🎉 Goal achieved!")
                    return True
            else:
                logger.warning("⚠️ Action failed")
                
            # Prevent infinite loops
            if step > 3 and self.current_context == "vscode":
                logger.error("❌ Stuck in VS Code context")
                break
        
        logger.warning(f"⚠️ Goal not achieved in {max_steps} steps")
        return False
    
    def check_goal_completion(self, goal: str) -> bool:
        """Check if goal has been achieved"""
        goal_lower = goal.lower()
        
        # Simple goal completion checks
        if "extract" in goal_lower and "repo" in goal_lower:
            return self.current_context == "github_web"
        
        if "github" in goal_lower and "repo" in goal_lower:
            return self.current_context == "github_web"
        
        if "instagram" in goal_lower:
            return self.current_context == "instagram_web"
        
        return False

# Main execution functions
async def demo_github_extraction():
    """Demo: Extract GitHub repositories intelligently"""
    agent = SmartWebAgent()
    
    print("🧠 Smart GitHub Repository Extraction")
    print("=" * 45)
    
    goal = "Navigate to GitHub, find my repositories, and extract all repository names"
    success = await agent.smart_navigate(goal)
    
    if success:
        print("\n🎉 Demo completed successfully!")
    else:
        print("\n⚠️ Demo completed with issues")

async def interactive_mode():
    """Interactive mode for custom goals"""
    agent = SmartWebAgent()
    
    print("🧠 Smart Web Agent - Interactive Mode")
    print("=" * 45)
    print("Context-aware navigation with browser focus management")
    print("\nExamples:")
    print("  • 'Go to GitHub and find my starred repositories'")
    print("  • 'Navigate to Instagram and find posts about soccer'")
    print("  • 'Extract all my GitHub repository names'")
    print()
    
    while True:
        try:
            goal = input("🎯 What's your goal? ").strip()
            
            if goal.lower() in ['quit', 'exit', 'q']:
                break
            
            if goal:
                print(f"\n🚀 Working on: {goal}")
                success = await agent.smart_navigate(goal)
                
                if success:
                    print("🎉 Goal achieved!")
                else:
                    print("⚠️ Goal not fully achieved, but progress made")
                
                print("\n" + "="*50 + "\n")
                
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

async def main():
    print("🧠 Smart Web Agent")
    print("Context-aware navigation with intelligent browser handling")
    print("=" * 60)
    
    print("Choose mode:")
    print("1. GitHub extraction demo")
    print("2. Interactive navigation")
    
    choice = input("Enter choice (1-2): ").strip()
    
    if choice == "2":
        await interactive_mode()
    else:
        await demo_github_extraction()

if __name__ == "__main__":
    asyncio.run(main())
