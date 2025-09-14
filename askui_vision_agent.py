#!/usr/bin/env python3
"""
AskUI-Style Vision Agent for macOS
Complete implementation with proper app opening and verification
"""

import asyncio
import time
import subprocess
import logging
import os
from datetime import datetime
from typing import Optional, Dict, Any
from PIL import Image
import pytesseract

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

class VisionAgent:
    """
    AskUI-style VisionAgent for natural language UI automation on macOS
    """
    
    def __init__(self):
        """Initialize the VisionAgent"""
        self.screenshot_dir = "/tmp/agent_screenshots"
        os.makedirs(self.screenshot_dir, exist_ok=True)
        self.step_counter = 0
        self.last_screenshot = None
        logger.info("VisionAgent initialized")
    
    def take_screenshot(self, name: str = "step") -> Optional[str]:
        """
        Take a screenshot using macOS screencapture
        
        Args:
            name: Name identifier for the screenshot
            
        Returns:
            Path to the screenshot file or None if failed
        """
        self.step_counter += 1
        timestamp = datetime.now().strftime("%H%M%S")
        screenshot_path = f"{self.screenshot_dir}/{name}_{timestamp}_{self.step_counter}.png"
        
        try:
            # Use macOS screencapture command (more reliable than pyautogui)
            result = subprocess.run([
                "screencapture", "-x", screenshot_path
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                logger.info(f"📸 Screenshot: {os.path.basename(screenshot_path)}")
                self.last_screenshot = screenshot_path
                return screenshot_path
            else:
                logger.error(f"Screenshot failed: {result.stderr}")
                return None
                
        except Exception as e:
            logger.error(f"Screenshot error: {e}")
            return None
    
    def analyze_screen(self, screenshot_path: str) -> Dict[str, Any]:
        """
        Analyze screenshot using OCR to understand screen content
        
        Args:
            screenshot_path: Path to screenshot file
            
        Returns:
            Dictionary with analysis results
        """
        try:
            img = Image.open(screenshot_path)
            
            # Extract text using OCR
            screen_text = pytesseract.image_to_string(img)
            text_lines = [line.strip() for line in screen_text.split('\n') if line.strip()]
            
            # Look for common UI elements
            has_spotlight = any('spotlight' in line.lower() or 'search' in line.lower() 
                             for line in text_lines[:10])  # Check first 10 lines
            
            # Check for specific apps
            has_calculator = any('calculator' in line.lower() for line in text_lines)
            has_safari = any('safari' in line.lower() for line in text_lines)
            
            analysis = {
                'text_lines': text_lines,
                'has_spotlight': has_spotlight,
                'has_calculator': has_calculator,
                'has_safari': has_safari,
                'text_preview': ' '.join(text_lines[:5])  # First 5 lines
            }
            
            logger.info(f"🔍 Screen analysis: {len(text_lines)} text elements found")
            return analysis
            
        except Exception as e:
            logger.error(f"Screen analysis error: {e}")
            return {'error': str(e)}
    
    def run_applescript(self, script: str, timeout: int = 10) -> bool:
        """
        Execute AppleScript command
        
        Args:
            script: AppleScript code to execute
            timeout: Maximum execution time
            
        Returns:
            True if successful, False otherwise
        """
        try:
            result = subprocess.run([
                "osascript", "-e", script
            ], capture_output=True, text=True, timeout=timeout)
            
            if result.returncode == 0:
                logger.info(f"✅ AppleScript success")
                return True
            else:
                logger.error(f"❌ AppleScript failed: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            logger.error("⏰ AppleScript timeout")
            return False
        except Exception as e:
            logger.error(f"💥 AppleScript error: {e}")
            return False
    
    def get_frontmost_app(self) -> str:
        """
        Get the name of the currently active (frontmost) application
        
        Returns:
            Name of frontmost app or empty string if failed
        """
        script = '''
        tell application "System Events"
            set frontApp to name of first application process whose frontmost is true
            return frontApp
        end tell
        '''
        
        try:
            result = subprocess.run([
                "osascript", "-e", script
            ], capture_output=True, text=True, timeout=5)
            
            if result.returncode == 0:
                app_name = result.stdout.strip()
                logger.info(f"🎯 Frontmost app: {app_name}")
                return app_name
            else:
                return ""
        except Exception as e:
            logger.error(f"Error getting frontmost app: {e}")
            return ""
    
    def wait_for_app_launch(self, app_name: str, max_wait: int = 10) -> bool:
        """
        Wait for a specific app to launch and become active
        
        Args:
            app_name: Name of the app to wait for
            max_wait: Maximum time to wait in seconds
            
        Returns:
            True if app became active, False if timeout
        """
        logger.info(f"⏳ Waiting for {app_name} to launch...")
        
        for i in range(max_wait):
            front_app = self.get_frontmost_app()
            
            if app_name.lower() in front_app.lower():
                logger.info(f"✅ {app_name} is now active!")
                return True
            
            time.sleep(1)
        
        logger.warning(f"⏰ {app_name} did not launch within {max_wait} seconds")
        return False
    
    def open_spotlight(self) -> bool:
        """
        Open Spotlight search using AppleScript
        
        Returns:
            True if successful
        """
        logger.info("🔍 Opening Spotlight...")
        script = '''
        tell application "System Events"
            keystroke space using {command down}
        end tell
        '''
        return self.run_applescript(script)
    
    def type_text(self, text: str) -> bool:
        """
        Type text using AppleScript
        
        Args:
            text: Text to type
            
        Returns:
            True if successful
        """
        logger.info(f"⌨️ Typing: '{text}'")
        
        # Escape quotes in text for AppleScript
        escaped_text = text.replace('"', '\\"')
        
        script = f'''
        tell application "System Events"
            keystroke "{escaped_text}"
        end tell
        '''
        return self.run_applescript(script)
    
    def press_key(self, key: str) -> bool:
        """
        Press a key using AppleScript
        
        Args:
            key: Key to press (e.g., 'return', 'escape', 'space')
            
        Returns:
            True if successful
        """
        logger.info(f"🎹 Pressing key: {key}")
        
        script = f'''
        tell application "System Events"
            key code {self._get_key_code(key)}
        end tell
        '''
        return self.run_applescript(script)
    
    def press_hotkey(self, key: str, modifiers: list = None) -> bool:
        """
        Press a hotkey combination
        
        Args:
            key: Main key
            modifiers: List of modifier keys (e.g., ['command', 'shift'])
            
        Returns:
            True if successful
        """
        if modifiers is None:
            modifiers = []
        
        modifier_str = ", ".join([f"{mod} down" for mod in modifiers])
        if modifier_str:
            modifier_str = f" using {{{modifier_str}}}"
        
        logger.info(f"🎹 Hotkey: {'+'.join(modifiers + [key])}")
        
        script = f'''
        tell application "System Events"
            keystroke "{key}"{modifier_str}
        end tell
        '''
        return self.run_applescript(script)
    
    def _get_key_code(self, key: str) -> int:
        """Get macOS key code for a key name"""
        key_codes = {
            'return': 36,
            'enter': 36,
            'escape': 53,
            'space': 49,
            'tab': 48,
            'delete': 51,
            'backspace': 51
        }
        return key_codes.get(key.lower(), 36)  # Default to return
    
    def open_app_via_spotlight(self, app_name: str) -> bool:
        """
        Open an application via Spotlight search
        
        Args:
            app_name: Name of the application to open
            
        Returns:
            True if app was successfully opened
        """
        logger.info(f"🚀 Opening {app_name} via Spotlight...")
        
        # Take before screenshot
        self.take_screenshot(f"before_opening_{app_name.lower()}")
        
        # Step 1: Open Spotlight
        if not self.open_spotlight():
            logger.error("Failed to open Spotlight")
            return False
        
        time.sleep(1.0)  # Wait for Spotlight to appear
        self.take_screenshot("spotlight_opened")
        
        # Step 2: Clear any existing search and type app name
        # First clear with Cmd+A
        self.press_hotkey("a", ["command"])
        time.sleep(0.2)
        
        # Type the app name
        if not self.type_text(app_name):
            logger.error(f"Failed to type {app_name}")
            return False
        
        time.sleep(1.5)  # Wait for search results
        self.take_screenshot(f"search_results_{app_name.lower()}")
        
        # Step 3: Press Enter to launch
        if not self.press_key("return"):
            logger.error("Failed to press Enter")
            return False
        
        # Step 4: Wait for app to launch
        success = self.wait_for_app_launch(app_name, max_wait=8)
        
        # Take after screenshot
        self.take_screenshot(f"after_opening_{app_name.lower()}")
        
        if success:
            logger.info(f"✅ Successfully opened {app_name}")
        else:
            logger.error(f"❌ Failed to open {app_name}")
        
        return success
    
    def close_current_app(self) -> bool:
        """
        Close the currently active application
        
        Returns:
            True if successful
        """
        logger.info("🚪 Closing current app...")
        return self.press_hotkey("q", ["command"])
    
    def scroll(self, direction: str = "down", amount: int = 3) -> bool:
        """
        Scroll in specified direction
        
        Args:
            direction: 'up' or 'down'
            amount: Number of scroll units
            
        Returns:
            True if successful
        """
        logger.info(f"📜 Scrolling {direction}")
        
        key_code = 125 if direction == "down" else 126  # Down or Up arrow
        
        script = f'''
        tell application "System Events"
            repeat {amount} times
                key code {key_code}
                delay 0.1
            end repeat
        end tell
        '''
        return self.run_applescript(script)
    
    async def act(self, instruction: str) -> bool:
        """
        Execute a natural language instruction (main AskUI-style interface)
        
        Args:
            instruction: Natural language instruction
            
        Returns:
            True if instruction was executed successfully
        """
        logger.info(f"🤖 Executing: '{instruction}'")
        
        # Normalize instruction
        inst_lower = instruction.lower().strip()
        
        try:
            # Screenshot commands
            if "screenshot" in inst_lower or "capture screen" in inst_lower:
                screenshot_path = self.take_screenshot("user_requested")
                return screenshot_path is not None
            
            # App opening commands
            elif "open spotlight" in inst_lower:
                return self.open_spotlight()
            
            elif "open calculator" in inst_lower:
                return self.open_app_via_spotlight("Calculator")
            
            elif "open safari" in inst_lower:
                return self.open_app_via_spotlight("Safari")
            
            elif "open chrome" in inst_lower or "open google chrome" in inst_lower:
                return self.open_app_via_spotlight("Google Chrome")
            
            elif "open finder" in inst_lower:
                return self.open_app_via_spotlight("Finder")
            
            elif "open textedit" in inst_lower or "open text edit" in inst_lower:
                return self.open_app_via_spotlight("TextEdit")
            
            # Typing commands
            elif "type" in inst_lower and ("'" in instruction or '"' in instruction):
                # Extract text to type
                if "'" in instruction:
                    start = instruction.find("'") + 1
                    end = instruction.rfind("'")
                    if start < end:
                        text = instruction[start:end]
                        return self.type_text(text)
                elif '"' in instruction:
                    start = instruction.find('"') + 1
                    end = instruction.rfind('"')
                    if start < end:
                        text = instruction[start:end]
                        return self.type_text(text)
                return False
            
            # Key press commands
            elif "press enter" in inst_lower or "hit enter" in inst_lower:
                return self.press_key("return")
            
            elif "press escape" in inst_lower:
                return self.press_key("escape")
            
            elif "press cmd+q" in inst_lower or "quit" in inst_lower:
                return self.press_hotkey("q", ["command"])
            
            elif "press cmd+space" in inst_lower:
                return self.press_hotkey("space", ["command"])
            
            elif "press cmd+l" in inst_lower:
                return self.press_hotkey("l", ["command"])
            
            # Scrolling commands
            elif "scroll down" in inst_lower:
                return self.scroll("down")
            
            elif "scroll up" in inst_lower:
                return self.scroll("up")
            
            # Wait commands
            elif "wait" in inst_lower:
                # Extract wait time if specified
                wait_time = 2.0  # default
                words = inst_lower.split()
                for word in words:
                    try:
                        if word.replace(".", "").isdigit():
                            wait_time = float(word)
                            break
                    except ValueError:
                        continue
                
                logger.info(f"⏰ Waiting {wait_time} seconds...")
                await asyncio.sleep(wait_time)
                return True
            
            # Complex multi-step commands (AskUI style)
            elif "," in instruction:
                # Split by comma and execute each part
                steps = [step.strip() for step in instruction.split(",")]
                success_count = 0
                
                for i, step in enumerate(steps, 1):
                    logger.info(f"📋 Step {i}/{len(steps)}: {step}")
                    if await self.act(step):
                        success_count += 1
                        await asyncio.sleep(0.5)  # Small delay between steps
                    else:
                        logger.warning(f"Step {i} failed: {step}")
                
                # Consider successful if most steps worked
                success_rate = success_count / len(steps)
                return success_rate >= 0.8
            
            else:
                logger.warning(f"❓ Unknown instruction: {instruction}")
                return False
                
        except Exception as e:
            logger.error(f"💥 Error executing instruction: {e}")
            return False

# Example usage and testing
async def demo_basic():
    """Basic demo showing AskUI-style usage"""
    print("🎬 AskUI-Style Vision Agent Demo")
    print("=" * 40)
    
    agent = VisionAgent()
    
    # AskUI-style natural language commands
    await agent.act("take a screenshot")
    await agent.act("open calculator")
    await agent.act("wait 2")
    await agent.act("press cmd+q")
    
    print("✅ Basic demo completed!")

async def demo_complex():
    """Complex demo with chained commands"""
    print("🎬 Complex Multi-step Demo")
    print("=" * 30)
    
    agent = VisionAgent()
    
    # Multi-step command (just like AskUI example)
    await agent.act("open spotlight, type 'safari', press enter")
    await agent.act("wait 3")
    await agent.act("press cmd+l, type 'google.com', press enter")
    await agent.act("wait for page to load")
    await agent.act("scroll down")
    await agent.act("press cmd+q")
    
    print("✅ Complex demo completed!")

async def main():
    """Main demo function"""
    print("🚀 AskUI-Style Vision Agent for macOS")
    print("Natural language UI automation")
    print("=" * 50)
    
    choice = input("Choose demo:\n1. Basic demo\n2. Complex demo\nEnter choice (1-2): ")
    
    if choice == "2":
        await demo_complex()
    else:
        await demo_basic()
    
    print(f"\n📸 Screenshots saved to: /tmp/agent_screenshots/")
    print("🎯 Usage in your code:")
    print("```python")
    print("from askui_vision_agent import VisionAgent")
    print("")
    print("agent = VisionAgent()")
    print("await agent.act('open spotlight, type calculator, press enter')")
    print("await agent.act('wait 2')")
    print("await agent.act('press cmd+q')")
    print("```")

if __name__ == "__main__":
    asyncio.run(main())
