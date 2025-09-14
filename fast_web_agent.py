#!/usr/bin/env python3
"""
Fast Web Agent - Immediate response with minimal delays
Optimized for speed and responsiveness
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

class FastWebAgent:
    """
    Fast, responsive web agent with minimal delays
    """
    
    def __init__(self):
        self.screenshot_dir = "/Users/khosilmurod/Desktop/web_screenshots"
        os.makedirs(self.screenshot_dir, exist_ok=True)
        self.step_counter = 0
        self.current_context = "unknown"
        self.browser_app = "Google Chrome"
        
        # Initialize Anthropic client
        api_key = os.getenv('ANTHROPIC_API_KEY', '')
        if api_key:
            self.client = Anthropic(api_key=api_key)
            logger.info("⚡ Fast Web Agent initialized with AI")
        else:
            self.client = None
            logger.warning("⚠️ No API key - using fast heuristic mode")
    
    def quick_browser_focus(self) -> bool:
        """Quick browser focus without delays"""
        try:
            script = f'''
            tell application "{self.browser_app}"
                activate
            end tell
            '''
            result = subprocess.run(["osascript", "-e", script], capture_output=True, timeout=3)
            if result.returncode == 0:
                logger.info(f"🌐 Browser focused")
                time.sleep(0.5)  # Minimal delay
                return True
            return False
        except Exception:
            return False
    
    def detect_context_fast(self, screenshot_path: str) -> str:
        """Fast context detection"""
        if not screenshot_path or not os.path.exists(screenshot_path):
            return "unknown"
        
        try:
            img = Image.open(screenshot_path)
            # Use smaller image for faster OCR
            img = img.resize((img.width // 2, img.height // 2))
            img_np = np.array(img)
            gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
            
            # Fast OCR with limited processing
            text = pytesseract.image_to_string(gray, config='--psm 6').lower()[:500]
            
            # Quick context patterns
            if any(word in text for word in ['vscode', 'explorer', '__pycache__']):
                return "vscode"
            elif any(word in text for word in ['github', 'repositories', 'starred']):
                return "github_web"
            elif any(word in text for word in ['instagram', 'stories', 'reels']):
                return "instagram_web"
            elif any(word in text for word in ['google', 'search']):
                return "browser_homepage"
            else:
                return "web_browser"
                
        except Exception:
            return "unknown"
    
    def take_screenshot_fast(self, name="step") -> str:
        """Fast screenshot capture"""
        self.step_counter += 1
        screenshot_path = f"{self.screenshot_dir}/{name}_{self.step_counter:03d}.png"
        
        result = subprocess.run([
            "screencapture", "-x", screenshot_path
        ], capture_output=True, timeout=5)
        
        if result.returncode == 0:
            self.current_context = self.detect_context_fast(screenshot_path)
            logger.info(f"📸 {os.path.basename(screenshot_path)} ({self.current_context})")
            return screenshot_path
        return ""
    
    def navigate_fast(self, url: str) -> bool:
        """Fast navigation"""
        script = f'''
        tell application "{self.browser_app}"
            if (count of windows) = 0 then make new window
            set URL of active tab of front window to "{url}"
        end tell
        '''
        
        result = subprocess.run(["osascript", "-e", script], capture_output=True, timeout=5)
        if result.returncode == 0:
            logger.info(f"🌐 → {url}")
            time.sleep(1)  # Minimal page load wait
            return True
        return False
    
    def click_text_fast(self, target_text: str, screenshot_path: str) -> bool:
        """Fast text clicking"""
        if not screenshot_path:
            return False
        
        try:
            img = Image.open(screenshot_path)
            # Smaller image for speed
            img = img.resize((img.width // 2, img.height // 2))
            img_np = np.array(img)
            gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
            
            data = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DICT, 
                                           config='--psm 6')
            
            target_lower = target_text.lower()
            
            for i, text in enumerate(data['text']):
                if text.strip() and data['conf'][i] > 40:
                    if target_lower in text.strip().lower():
                        # Scale back to original coordinates
                        x = (data['left'][i] + data['width'][i] // 2) * 2
                        y = (data['top'][i] + data['height'][i] // 2) * 2
                        
                        # Quick click
                        subprocess.run([
                            "osascript", "-e", 
                            f'tell application "System Events" to click at {{{x}, {y}}}'
                        ], capture_output=True, timeout=3)
                        
                        logger.info(f"🖱️ Clicked '{target_text}' at ({x}, {y})")
                        return True
            
            logger.warning(f"❌ '{target_text}' not found")
            return False
            
        except Exception as e:
            logger.error(f"❌ Click failed: {e}")
            return False
    
    def scroll_fast(self, direction: str = "down") -> bool:
        """Fast scrolling with multiple methods"""
        # Method 1: Key-based scrolling (most reliable)
        try:
            if direction == "down":
                # Use arrow keys or page down
                script = '''
                tell application "System Events"
                    key code 125
                    key code 125
                    key code 125
                end tell
                '''
            else:
                script = '''
                tell application "System Events"
                    key code 126
                    key code 126
                    key code 126
                end tell
                '''
            
            result = subprocess.run(["osascript", "-e", script], capture_output=True, timeout=3)
            if result.returncode == 0:
                logger.info(f"📜 {direction}")
                return True
        except Exception:
            pass
        
        # Method 2: Scroll wheel simulation
        try:
            amount = -5 if direction == "down" else 5
            script = f'''
            tell application "System Events"
                scroll (mouse location) by {amount}
            end tell
            '''
            
            result = subprocess.run(["osascript", "-e", script], capture_output=True, timeout=3)
            if result.returncode == 0:
                logger.info(f"📜 {direction} (scroll)")
                return True
        except Exception:
            pass
        
        # Method 3: Space key for page down
        try:
            if direction == "down":
                script = 'tell application "System Events" to key code 49'  # Space key
            else:
                script = 'tell application "System Events" to keystroke "k"'  # Up in many apps
            
            result = subprocess.run(["osascript", "-e", script], capture_output=True, timeout=3)
            if result.returncode == 0:
                logger.info(f"📜 {direction} (key)")
                return True
        except Exception:
            pass
        
        return False
    
    def make_fast_decision(self, goal: str) -> Dict[str, Any]:
        """Fast decision making based on context and goal"""
        goal_lower = goal.lower()
        
        # Context-based fast decisions
        if self.current_context == "vscode":
            return {
                "action": "focus_browser",
                "target": "",
                "reasoning": "In VS Code, focus browser"
            }
        
        # Goal-based decisions
        if "instagram" in goal_lower and self.current_context != "instagram_web":
            return {
                "action": "navigate", 
                "target": "https://instagram.com",
                "reasoning": "Need to go to Instagram"
            }
        
        if "github" in goal_lower and self.current_context != "github_web":
            return {
                "action": "navigate",
                "target": "https://github.com",
                "reasoning": "Need to go to GitHub"
            }
        
        if "telegram" in goal_lower and self.current_context != "telegram_web":
            return {
                "action": "navigate",
                "target": "https://web.telegram.org",
                "reasoning": "Need to go to Telegram"
            }
        
        # Instagram-specific actions
        if self.current_context == "instagram_web":
            # If goal is to find specific content, keep scrolling
            if any(keyword in goal_lower for keyword in ["find", "search", "about", "regarding"]):
                if any(content in goal_lower for content in ["soccer", "football", "rapper", "music", "post"]):
                    return {
                        "action": "scroll_key",
                        "target": "down", 
                        "reasoning": "Continue scrolling to find specific content"
                    }
            
            if "search" in goal_lower:
                return {
                    "action": "click",
                    "target": "search",
                    "reasoning": "Click search to find content"
                }
            
            # Default for Instagram - scroll to explore
            return {
                "action": "scroll_key",
                "target": "down",
                "reasoning": "Scroll Instagram feed"
            }
        
        # GitHub-specific actions  
        if self.current_context == "github_web":
            if "repo" in goal_lower:
                return {
                    "action": "click",
                    "target": "repositories",
                    "reasoning": "Click repositories link"
                }
            if "starred" in goal_lower:
                return {
                    "action": "click", 
                    "target": "starred",
                    "reasoning": "Click starred repositories"
                }
        
        # Default action - try key-based scrolling
        return {
            "action": "scroll_key",
            "target": "down",
            "reasoning": "Scroll to explore content"
        }
    
    def scroll_with_keys(self, direction: str = "down") -> bool:
        """Scroll using keyboard keys (most reliable method)"""
        try:
            if direction == "down":
                # Use space key for page down (most reliable for web pages)
                script = 'tell application "System Events" to key code 49'  # Space key
            else:
                # Use shift+space for page up
                script = 'tell application "System Events" to keystroke " " using {shift down}'
            
            result = subprocess.run(["osascript", "-e", script], capture_output=True, timeout=3)
            if result.returncode == 0:
                logger.info(f"📜 {direction} (space key)")
                time.sleep(0.2)  # Brief pause to let page scroll
                return True
            
            # Fallback: try arrow keys
            if direction == "down":
                script = 'tell application "System Events" to key code 125'  # Down arrow
            else:
                script = 'tell application "System Events" to key code 126'  # Up arrow
                
            result = subprocess.run(["osascript", "-e", script], capture_output=True, timeout=3)
            if result.returncode == 0:
                logger.info(f"📜 {direction} (arrow)")
                return True
                
        except Exception as e:
            logger.error(f"Key scroll failed: {e}")
        
        return False
    
    def execute_fast(self, decision: Dict[str, Any]) -> bool:
        """Fast action execution"""
        action = decision.get('action', '').lower()
        target = decision.get('target', '')
        
        try:
            if action == 'focus_browser':
                return self.quick_browser_focus()
            
            elif action == 'navigate':
                return self.navigate_fast(target)
            
            elif action == 'click':
                screenshot = self.take_screenshot_fast("click")
                return self.click_text_fast(target, screenshot) 
            
            elif action == 'scroll':
                return self.scroll_fast(target)
            
            elif action == 'scroll_key':
                return self.scroll_with_keys(target)
            
            elif action == 'wait':
                time.sleep(0.5)  # Minimal wait
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"❌ Action failed: {e}")
            return False
    
    def check_content_for_keywords(self, screenshot_path: str, keywords: List[str]) -> bool:
        """Check if current screen contains specific keywords"""
        if not screenshot_path or not os.path.exists(screenshot_path):
            return False
        
        try:
            img = Image.open(screenshot_path)
            # Use smaller image for faster processing
            img = img.resize((img.width // 2, img.height // 2))
            img_np = np.array(img)
            gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
            
            # Fast OCR
            text = pytesseract.image_to_string(gray, config='--psm 6').lower()
            
            # Check for any keyword
            for keyword in keywords:
                if keyword.lower() in text:
                    logger.info(f"🎯 Found keyword '{keyword}' on screen!")
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"❌ Content check failed: {e}")
            return False
    
    def extract_keywords_from_goal(self, goal: str) -> List[str]:
        """Extract search keywords from goal"""
        goal_lower = goal.lower()
        keywords = []
        
        # Extract specific topics
        if "soccer" in goal_lower or "football" in goal_lower:
            keywords.extend(["soccer", "football", "goal", "fifa", "world cup", "premier league"])
        
        if "rapper" in goal_lower or "hip hop" in goal_lower or "rap" in goal_lower:
            keywords.extend(["rapper", "hip hop", "rap", "drake", "kendrick", "travis", "kanye"])
        
        if "music" in goal_lower:
            keywords.extend(["music", "song", "album", "artist", "concert"])
        
        if "basketball" in goal_lower:
            keywords.extend(["basketball", "nba", "lebron", "curry", "lakers"])
        
        return keywords
    
    def check_goal_fast(self, goal: str, screenshot_path: str = "") -> bool:
        """Enhanced goal completion check with content analysis"""
        goal_lower = goal.lower()
        
        # For content-finding goals, check if we found the content
        if any(keyword in goal_lower for keyword in ["find", "search", "about", "regarding"]):
            if screenshot_path:
                keywords = self.extract_keywords_from_goal(goal)
                if keywords:
                    return self.check_content_for_keywords(screenshot_path, keywords)
        
        # For navigation goals, check context
        if "instagram" in goal_lower and "find" not in goal_lower:
            return self.current_context == "instagram_web"
        
        if "github" in goal_lower and "find" not in goal_lower:
            return self.current_context == "github_web"
        
        return False
    
    async def fast_navigate(self, goal: str, max_steps: int = 12) -> bool:
        """Fast navigation with persistent content searching"""
        logger.info(f"⚡ Goal: {goal}")
        
        # Extract keywords for content-finding goals
        search_keywords = self.extract_keywords_from_goal(goal)
        is_content_search = any(keyword in goal.lower() for keyword in ["find", "search", "about", "regarding"])
        
        consecutive_scrolls = 0
        max_consecutive_scrolls = 8  # Prevent infinite scrolling
        
        for step in range(1, max_steps + 1):
            logger.info(f"\n🚀 STEP {step}/{max_steps}")
            
            # Quick screenshot
            screenshot = self.take_screenshot_fast(f"step_{step}")
            if not screenshot:
                break
            
            # Handle VS Code context immediately
            if self.current_context == "vscode":
                logger.info("📱 VS Code detected - focusing browser...")
                if self.quick_browser_focus():
                    time.sleep(0.5)
                    screenshot = self.take_screenshot_fast(f"step_{step}_browser")
            
            # For content search goals, check if we found the content
            if is_content_search and search_keywords and screenshot:
                if self.check_content_for_keywords(screenshot, search_keywords):
                    logger.info("🎉 Found target content!")
                    return True
            
            # Fast decision
            decision = self.make_fast_decision(goal)
            logger.info(f"💡 {decision['action']} → {decision.get('target', 'N/A')}")
            
            # Track consecutive scrolling to prevent getting stuck
            if decision['action'] == 'scroll_key':
                consecutive_scrolls += 1
            else:
                consecutive_scrolls = 0
            
            # If we've scrolled too much without finding content, try different approach
            if consecutive_scrolls > max_consecutive_scrolls:
                logger.info("🔄 Too much scrolling, trying search instead...")
                if self.current_context == "instagram_web":
                    decision = {
                        "action": "click",
                        "target": "search",
                        "reasoning": "Switch to search after extensive scrolling"
                    }
                    consecutive_scrolls = 0
            
            # Execute immediately
            success = self.execute_fast(decision)
            
            if success:
                logger.info("✅ Done")
                
                # For non-content goals, use standard goal check
                if not is_content_search and self.check_goal_fast(goal, screenshot):
                    logger.info("🎉 Goal reached!")
                    return True
                    
                time.sleep(0.4)  # Slightly longer wait to see content
            else:
                logger.warning("⚠️ Failed")
                time.sleep(0.2)
        
        logger.info("⚠️ Max steps reached")
        
        # Final check for content even if max steps reached
        if is_content_search and search_keywords:
            final_screenshot = self.take_screenshot_fast("final_check")
            if final_screenshot and self.check_content_for_keywords(final_screenshot, search_keywords):
                logger.info("🎉 Found content at final check!")
                return True
        
        return False

# Quick demo functions
async def instagram_soccer_demo():
    """Demo: Find soccer post on Instagram"""
    agent = FastWebAgent()
    
    print("⚡ Fast Instagram Soccer Search")
    print("=" * 35)
    
    goal = "Go to Instagram and scroll to find posts about soccer"
    success = await agent.fast_navigate(goal)
    
    print(f"\nResult: {'🎉 Success' if success else '⚠️ Partial'}")

async def github_repos_demo():
    """Demo: Access GitHub repositories"""
    agent = FastWebAgent()
    
    print("⚡ Fast GitHub Repository Access")
    print("=" * 35)
    
    goal = "Go to GitHub and access my repositories"
    success = await agent.fast_navigate(goal)
    
    print(f"\nResult: {'🎉 Success' if success else '⚠️ Partial'}")

async def interactive_fast_mode():
    """Fast interactive mode"""
    agent = FastWebAgent()
    
    print("⚡ Fast Web Agent - Interactive Mode")
    print("=" * 40)
    print("Optimized for speed and immediate response")
    print("\nExamples:")
    print("  • 'Go to Instagram and scroll down'")
    print("  • 'Navigate to GitHub repositories'")
    print("  • 'Find soccer posts on Instagram'")
    print()
    
    while True:
        try:
            goal = input("⚡ Quick goal: ").strip()
            
            if goal.lower() in ['quit', 'exit', 'q']:
                break
            
            if goal:
                print(f"\n🚀 Working: {goal}")
                start_time = time.time()
                
                success = await agent.fast_navigate(goal)
                
                elapsed = time.time() - start_time
                print(f"{'🎉 Success' if success else '⚠️ Partial'} in {elapsed:.1f}s")
                print("\n" + "="*40 + "\n")
                
        except KeyboardInterrupt:
            print("\n👋 Fast exit!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

async def main():
    print("⚡ Fast Web Agent")
    print("Optimized for speed and immediate response")
    print("=" * 45)
    
    print("Choose mode:")
    print("1. Instagram soccer demo")
    print("2. GitHub repositories demo")
    print("3. Interactive fast mode")
    
    choice = input("Choice (1-3): ").strip()
    
    if choice == "2":
        await github_repos_demo()
    elif choice == "3":
        await interactive_fast_mode()
    else:
        await instagram_soccer_demo()

if __name__ == "__main__":
    asyncio.run(main())
