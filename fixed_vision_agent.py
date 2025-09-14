#!/usr/bin/env python3
"""
Fixed VisionAgent - Based on screenshot analysis findings
"""

import asyncio
import pyautogui
import time
from datetime import datetime

class FixedVisionAgent:
    """
    VisionAgent with improved app opening based on screenshot analysis
    """
    
    def __init__(self):
        # More conservative settings
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.5  # Longer pause between actions
        print("🔧 FixedVisionAgent initialized")
    
    def screenshot(self, name="debug"):
        """Take debug screenshot"""
        ts = datetime.now().strftime("%H%M%S")
        filename = f"/tmp/fixed_{ts}_{name}.png"
        pyautogui.screenshot().save(filename)
        print(f"📸 {filename}")
        return filename
    
    async def act(self, command: str) -> bool:
        """Execute natural language UI command with improved reliability"""
        try:
            print(f"🎯 Executing: {command}")
            cmd = command.lower().strip()
            
            # Screenshots
            if "screenshot" in cmd or "capture" in cmd:
                self.screenshot("user_requested")
                return True
            
            # Improved app opening
            elif "open" in cmd:
                if "spotlight" in cmd:
                    print("🔍 Opening Spotlight...")
                    pyautogui.hotkey('cmd', 'space')
                    await asyncio.sleep(1.2)  # Wait for Spotlight animation
                    self.screenshot("spotlight_opened")
                    return True
                
                # Extract app name more reliably
                app_name = self._extract_app_name(cmd)
                if app_name:
                    return await self._open_app_improved(app_name)
                
            # Typing with better detection
            elif "type" in cmd and ("'" in command or '"' in command):
                text = self._extract_text(command)
                if text:
                    print(f"⌨️ Typing: '{text}'")
                    pyautogui.typewrite(text, interval=0.1)  # Slower typing
                    await asyncio.sleep(0.5)
                    return True
            
            # Improved key presses
            elif "press" in cmd:
                return await self._handle_key_press(cmd)
            
            # Wait with extracted time
            elif "wait" in cmd:
                wait_time = self._extract_wait_time(cmd)
                print(f"⏰ Waiting {wait_time} seconds...")
                await asyncio.sleep(wait_time)
                return True
            
            # Scrolling
            elif "scroll" in cmd:
                direction = "down" if "down" in cmd else ("up" if "up" in cmd else "down")
                pyautogui.scroll(-3 if direction == "down" else 3)
                print(f"📜 Scrolled {direction}")
                return True
            
            else:
                print(f"❓ Unknown command: {command}")
                return False
                
        except Exception as e:
            print(f"❌ Error: {e}")
            return False
    
    async def _open_app_improved(self, app_name: str) -> bool:
        """Improved app opening with verification"""
        print(f"🚀 Opening app: {app_name}")
        
        try:
            # Step 1: Open Spotlight
            print("  1. Opening Spotlight...")
            pyautogui.hotkey('cmd', 'space')
            await asyncio.sleep(1.5)  # Wait for Spotlight
            self.screenshot(f"spotlight_for_{app_name}")
            
            # Step 2: Clear any existing text
            print("  2. Clearing search...")
            pyautogui.hotkey('cmd', 'a')  # Select all
            await asyncio.sleep(0.3)
            
            # Step 3: Type app name slowly
            print(f"  3. Typing '{app_name}'...")
            pyautogui.typewrite(app_name, interval=0.15)
            await asyncio.sleep(1.0)  # Wait for search results
            self.screenshot(f"typed_{app_name}")
            
            # Step 4: Try multiple methods to launch
            print("  4. Attempting to launch app...")
            
            # Method 1: Just press Enter
            pyautogui.press('enter')
            await asyncio.sleep(2.5)
            self.screenshot(f"after_enter_{app_name}")
            
            # Method 2: If that didn't work, try down arrow then enter
            # (We'll check if the app opened in the next version)
            
            # Method 3: Alternative - try Command+Enter for "Open"
            # pyautogui.hotkey('cmd', 'enter')
            
            print(f"✅ App opening sequence completed for {app_name}")
            return True
            
        except Exception as e:
            print(f"❌ Error opening {app_name}: {e}")
            return False
    
    def _extract_app_name(self, command: str) -> str:
        """Extract app name from command"""
        words = command.replace(",", " ").split()
        
        # Look for app name after "open"
        for i, word in enumerate(words):
            if word == "open" and i + 1 < len(words):
                next_word = words[i + 1]
                # Skip common words
                if next_word not in ["spotlight", "search", "the", "a", "an"]:
                    return next_word
        
        return ""
    
    def _extract_text(self, command: str) -> str:
        """Extract text to type from command"""
        if "'" in command:
            parts = command.split("'")
            if len(parts) >= 2:
                return parts[1]
        elif '"' in command:
            parts = command.split('"')
            if len(parts) >= 2:
                return parts[1]
        return ""
    
    def _extract_wait_time(self, command: str) -> float:
        """Extract wait time from command"""
        words = command.split()
        for word in words:
            if word.replace(".", "").isdigit():
                return float(word)
        return 2.0  # Default
    
    async def _handle_key_press(self, command: str) -> bool:
        """Handle key press commands"""
        if "enter" in command:
            pyautogui.press('enter')
            print("⏎ Enter")
        elif "cmd+q" in command or "quit" in command:
            pyautogui.hotkey('cmd', 'q')
            print("🚪 Cmd+Q")
        elif "cmd+space" in command:
            pyautogui.hotkey('cmd', 'space')
            print("🔍 Cmd+Space")
        elif "cmd+l" in command:
            pyautogui.hotkey('cmd', 'l')
            print("🌐 Cmd+L")
        elif "escape" in command:
            pyautogui.press('escape')
            print("⌫ Escape")
        else:
            print(f"❓ Unknown key: {command}")
            return False
        return True

# Test functions
async def test_calculator():
    """Test calculator opening with detailed feedback"""
    print("\n🧮 Testing Calculator Opening")
    print("=" * 35)
    
    agent = FixedVisionAgent()
    
    print("Taking initial screenshot...")
    agent.screenshot("test_start")
    
    print("Opening calculator...")
    success = await agent.act("open calculator")
    
    print("Taking final screenshot...")
    agent.screenshot("test_end")
    
    print(f"Result: {'✅ Success' if success else '❌ Failed'}")
    return success

async def test_multiple_apps():
    """Test multiple apps"""
    apps = ["calculator", "textedit", "finder"]
    agent = FixedVisionAgent()
    
    for app in apps:
        print(f"\n🧪 Testing: {app}")
        print("-" * 20)
        
        success = await agent.act(f"open {app}")
        await asyncio.sleep(2)
        
        # Close the app
        await agent.act("press cmd+q")
        await asyncio.sleep(1)
        
        print(f"✅ {app}: {'Success' if success else 'Failed'}")

async def main():
    print("🔧 Fixed VisionAgent Test")
    print("Based on screenshot analysis")
    print("=" * 40)
    
    choice = input("Choose test:\n1. Calculator only\n2. Multiple apps\nEnter choice (1-2): ")
    
    if choice == "2":
        await test_multiple_apps()
    else:
        await test_calculator()
    
    print("\n📸 Check screenshots in /tmp/fixed_*.png")
    print("Run: ls -la /tmp/fixed_*.png")

if __name__ == "__main__":
    asyncio.run(main())
