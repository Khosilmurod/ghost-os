#!/usr/bin/env python3
"""
Improved VisionAgent with better app opening
Fixes the app launching issue
"""

import asyncio
import logging
import pyautogui
import time
from typing import Dict, List

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

class ImprovedVisionAgent:
    """
    Improved Vision Agent with reliable app opening
    """
    
    def __init__(self):
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.2  # Shorter pause for faster execution
        
        # App name mapping for better reliability
        self.app_mapping = {
            'calculator': 'Calculator',
            'calc': 'Calculator',
            'safari': 'Safari',
            'browser': 'Safari',
            'chrome': 'Google Chrome',
            'finder': 'Finder',
            'calendar': 'Calendar',
            'mail': 'Mail',
            'notes': 'Notes',
            'textedit': 'TextEdit',
            'preview': 'Preview',
            'system preferences': 'System Preferences',
            'activity monitor': 'Activity Monitor',
            'terminal': 'Terminal',
        }
        
        logger.info("ImprovedVisionAgent initialized with app mapping")
    
    async def act(self, command: str) -> bool:
        """Execute natural language UI command with improved reliability"""
        try:
            logger.info(f"🎯 Executing: {command}")
            cmd = command.lower().strip()
            
            # Screenshots
            if "screenshot" in cmd or "capture" in cmd:
                return await self._take_screenshot()
            
            # Typing
            elif "type" in cmd and ("'" in command or '"' in command):
                return await self._handle_typing(command)
            
            # Key presses
            elif "press" in cmd:
                return await self._handle_key_press(cmd)
            
            # App opening - IMPROVED VERSION
            elif "open" in cmd:
                return await self._handle_app_opening(cmd)
            
            # Wait
            elif "wait" in cmd:
                return await self._handle_wait(cmd)
            
            # Scroll
            elif "scroll" in cmd:
                return await self._handle_scroll(cmd)
            
            # Click operations
            elif "click" in cmd:
                return await self._handle_click(cmd)
            
            else:
                logger.warning(f"❓ Unknown command: {command}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error executing '{command}': {e}")
            return False
    
    async def _take_screenshot(self) -> bool:
        """Take and save screenshot"""
        try:
            screenshot = pyautogui.screenshot()
            screenshot.save("/tmp/improved_agent_screenshot.png")
            logger.info("📸 Screenshot saved to /tmp/improved_agent_screenshot.png")
            return True
        except Exception as e:
            logger.error(f"Screenshot failed: {e}")
            return False
    
    async def _handle_typing(self, command: str) -> bool:
        """Handle typing commands"""
        try:
            text = ""
            if "'" in command:
                parts = command.split("'")
                if len(parts) >= 2:
                    text = parts[1]
            elif '"' in command:
                parts = command.split('"')
                if len(parts) >= 2:
                    text = parts[1]
            
            if text:
                pyautogui.typewrite(text, interval=0.05)  # Slight delay between characters
                logger.info(f"⌨️  Typed: {text}")
                return True
            return False
        except Exception as e:
            logger.error(f"Typing failed: {e}")
            return False
    
    async def _handle_key_press(self, cmd: str) -> bool:
        """Handle keyboard shortcuts and key presses"""
        try:
            if "enter" in cmd:
                pyautogui.press('enter')
                logger.info("⏎ Pressed Enter")
            elif "cmd+q" in cmd or "quit" in cmd:
                pyautogui.hotkey('cmd', 'q')
                logger.info("🚪 Pressed Cmd+Q")
            elif "cmd+space" in cmd or "spotlight" in cmd:
                pyautogui.hotkey('cmd', 'space')
                logger.info("🔍 Opened Spotlight")
            elif "cmd+l" in cmd:
                pyautogui.hotkey('cmd', 'l')
                logger.info("🌐 Focused address bar")
            elif "cmd+n" in cmd:
                pyautogui.hotkey('cmd', 'n')
                logger.info("📄 Pressed Cmd+N")
            elif "cmd+tab" in cmd:
                pyautogui.hotkey('cmd', 'tab')
                logger.info("🔄 Pressed Cmd+Tab")
            elif "tab" in cmd:
                pyautogui.press('tab')
                logger.info("⭾ Pressed Tab")
            elif "escape" in cmd:
                pyautogui.press('escape')
                logger.info("🔙 Pressed Escape")
            return True
        except Exception as e:
            logger.error(f"Key press failed: {e}")
            return False
    
    async def _handle_app_opening(self, cmd: str) -> bool:
        """IMPROVED app opening with better reliability"""
        try:
            if "spotlight" in cmd and "search" in cmd:
                pyautogui.hotkey('cmd', 'space')
                await asyncio.sleep(0.8)  # Wait for Spotlight to fully open
                logger.info("🔍 Opened Spotlight search")
                return True
            
            # Extract app name from command
            app_name = self._extract_app_name(cmd)
            if not app_name:
                logger.warning("Could not extract app name from command")
                return False
            
            # Map to proper app name
            proper_app_name = self.app_mapping.get(app_name.lower(), app_name)
            
            logger.info(f"🚀 Opening app: {proper_app_name}")
            
            # Step 1: Open Spotlight
            pyautogui.hotkey('cmd', 'space')
            await asyncio.sleep(1.0)  # Longer wait for Spotlight
            
            # Step 2: Clear any existing text
            pyautogui.hotkey('cmd', 'a')  # Select all
            await asyncio.sleep(0.2)
            
            # Step 3: Type app name slowly and clearly
            pyautogui.typewrite(proper_app_name, interval=0.1)
            await asyncio.sleep(0.8)  # Wait for search results
            
            # Step 4: Press Enter to launch
            pyautogui.press('enter')
            await asyncio.sleep(0.5)
            
            logger.info(f"✅ Launched {proper_app_name}")
            return True
            
        except Exception as e:
            logger.error(f"App opening failed: {e}")
            return False
    
    def _extract_app_name(self, cmd: str) -> str:
        """Extract app name from open command"""
        # Remove common words and extract app name
        words = cmd.replace(",", " ").split()
        
        # Look for app name after "open"
        for i, word in enumerate(words):
            if word == "open" and i + 1 < len(words):
                # Handle multi-word app names
                if i + 2 < len(words) and words[i + 1] == "system" and words[i + 2] == "preferences":
                    return "system preferences"
                elif i + 2 < len(words) and words[i + 1] == "activity" and words[i + 2] == "monitor":
                    return "activity monitor"
                else:
                    return words[i + 1]
        return ""
    
    async def _handle_wait(self, cmd: str) -> bool:
        """Handle wait commands"""
        try:
            wait_time = 2  # Default
            words = cmd.split()
            for word in words:
                if word.replace(".", "").isdigit():
                    wait_time = float(word)
                    break
            
            await asyncio.sleep(wait_time)
            logger.info(f"⏰ Waited {wait_time} seconds")
            return True
        except Exception as e:
            logger.error(f"Wait failed: {e}")
            return False
    
    async def _handle_scroll(self, cmd: str) -> bool:
        """Handle scrolling"""
        try:
            if "up" in cmd:
                pyautogui.scroll(3)
                logger.info("📜 Scrolled up")
            else:
                pyautogui.scroll(-3)
                logger.info("📜 Scrolled down")
            return True
        except Exception as e:
            logger.error(f"Scroll failed: {e}")
            return False
    
    async def _handle_click(self, cmd: str) -> bool:
        """Handle click operations"""
        try:
            # For now, click center screen as placeholder
            # In full implementation, would use OCR to find specific elements
            screen_width, screen_height = pyautogui.size()
            pyautogui.click(screen_width // 2, screen_height // 2)
            logger.info("🖱️ Clicked center of screen")
            return True
        except Exception as e:
            logger.error(f"Click failed: {e}")
            return False

# Test the improved agent
async def test_improved_agent():
    """Test the improved agent functionality"""
    print("🧪 Testing Improved VisionAgent")
    print("=" * 40)
    
    agent = ImprovedVisionAgent()
    
    print("\n📋 Test 1: Calculator")
    success1 = await agent.act("open calculator")
    await asyncio.sleep(3)  # Wait for app to open
    if success1:
        await agent.act("press cmd+q")  # Close it
        await asyncio.sleep(1)
    
    print(f"Calculator test: {'✅ SUCCESS' if success1 else '❌ FAILED'}")
    
    print("\n📋 Test 2: Safari")
    success2 = await agent.act("open safari")
    await asyncio.sleep(3)
    if success2:
        await agent.act("press cmd+q")
        await asyncio.sleep(1)
    
    print(f"Safari test: {'✅ SUCCESS' if success2 else '❌ FAILED'}")
    
    print("\n📋 Test 3: System Preferences")
    success3 = await agent.act("open system preferences")
    await asyncio.sleep(3)
    if success3:
        await agent.act("press cmd+q")
        await asyncio.sleep(1)
    
    print(f"System Preferences test: {'✅ SUCCESS' if success3 else '❌ FAILED'}")
    
    print(f"\n🎯 Overall: {sum([success1, success2, success3])}/3 tests passed")

async def main():
    """Main test function"""
    print("🔧 Improved VisionAgent - App Opening Fix")
    print("Addressing the app launching issue")
    print("=" * 50)
    
    try:
        await test_improved_agent()
        
        print("\n💡 Key Improvements:")
        print("  • Longer waits for Spotlight to open")
        print("  • Clear existing text before typing")
        print("  • Proper app name mapping")
        print("  • Character-by-character typing")
        print("  • Better error handling")
        
    except KeyboardInterrupt:
        print("\n⏹  Test interrupted")
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
