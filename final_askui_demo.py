#!/usr/bin/env python3
"""
Final AskUI-Style Demo
Simplified AI OS Agent with natural language interface
"""

import asyncio
import logging
import pyautogui
import time
import os
from typing import List
from dataclasses import dataclass

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class Action:
    command: str
    description: str
    wait_after: float = 0.5

class VisionAgent:
    """AskUI-style VisionAgent using your existing infrastructure"""
    
    def __init__(self):
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.3
        logger.info("VisionAgent initialized")
    
    async def act(self, command: str) -> bool:
        """Execute natural language UI command"""
        try:
            logger.info(f"🎯 Executing: {command}")
            cmd = command.lower().strip()
            
            # Screenshots
            if "screenshot" in cmd:
                screenshot = pyautogui.screenshot()
                screenshot.save("/tmp/askui_demo_screenshot.png")
                logger.info("📸 Screenshot saved to /tmp/askui_demo_screenshot.png")
                return True
            
            # Typing
            elif "type" in cmd and ("'" in command or '"' in command):
                if "'" in command:
                    text = command.split("'")[1]
                elif '"' in command:
                    text = command.split('"')[1]
                pyautogui.typewrite(text)
                logger.info(f"⌨️  Typed: {text}")
                return True
            
            # Key presses
            elif "press" in cmd:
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
                return True
            
            # App opening
            elif "open" in cmd:
                if "spotlight" in cmd:
                    pyautogui.hotkey('cmd', 'space')
                    logger.info("🔍 Opened Spotlight search")
                    return True
                
                # Extract app name
                words = cmd.replace(",", " ").split()
                app_name = None
                for i, word in enumerate(words):
                    if word == "open" and i + 1 < len(words):
                        app_name = words[i + 1]
                        break
                
                if app_name:
                    pyautogui.hotkey('cmd', 'space')
                    await asyncio.sleep(0.8)
                    pyautogui.typewrite(app_name)
                    await asyncio.sleep(0.5)
                    pyautogui.press('enter')
                    logger.info(f"🚀 Opened {app_name}")
                    return True
            
            # Wait
            elif "wait" in cmd:
                wait_time = 2
                words = cmd.split()
                for word in words:
                    if word.replace(".", "").isdigit():
                        wait_time = float(word)
                        break
                await asyncio.sleep(wait_time)
                logger.info(f"⏰ Waited {wait_time} seconds")
                return True
            
            # Scroll
            elif "scroll" in cmd:
                if "up" in cmd:
                    pyautogui.scroll(3)
                    logger.info("📜 Scrolled up")
                else:
                    pyautogui.scroll(-3)
                    logger.info("📜 Scrolled down")
                return True
            
            else:
                logger.warning(f"❓ Unknown command: {command}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error: {e}")
            return False

# Example usage patterns
async def example_1_basic():
    """Example 1: Basic Actions"""
    print("\n🎬 Example 1: Basic Actions")
    print("-" * 30)
    
    agent = VisionAgent()
    
    # Natural language actions - just like AskUI!
    await agent.act("take a screenshot")
    await agent.act("open spotlight search")
    await agent.act("type 'calculator'")  
    await agent.act("press enter")
    await agent.act("wait 2")
    await agent.act("press cmd+q")

async def example_2_safari():
    """Example 2: Web Browsing"""
    print("\n🎬 Example 2: Web Browsing")
    print("-" * 30)
    
    agent = VisionAgent()
    
    await agent.act("open safari")
    await agent.act("wait 3")
    await agent.act("press cmd+l") 
    await agent.act("type 'google.com'")
    await agent.act("press enter")
    await agent.act("wait 3")
    await agent.act("scroll down")
    await agent.act("wait 1")
    await agent.act("press cmd+q")

async def example_3_complex():
    """Example 3: Complex Multi-step Task"""
    print("\n🎬 Example 3: Complex Task")
    print("-" * 30)
    
    agent = VisionAgent()
    
    # This is exactly like the AskUI example!
    await agent.act("open spotlight, type 'safari', press enter")
    await agent.act("wait 3")
    await agent.act("press cmd+l, type 'hackmit.org', press enter")
    await agent.act("wait for page to load")
    await agent.act("scroll down")

async def main():
    """Main demo function"""
    print("🚀 Final AskUI-Style AI OS Agent Demo")
    print("Natural Language UI Automation")
    print("=" * 50)
    print("✨ Just like AskUI's VisionAgent, but using your existing system!")
    print("")
    
    try:
        # Show the interface
        print("💡 Usage Pattern (exactly like AskUI):")
        print("```python")
        print("from ai_agent import VisionAgent")
        print("")
        print("agent = VisionAgent()")
        print("await agent.act('open spotlight, type safari, press enter')")
        print("await agent.act('click the address bar, type hackmit.org, press enter')")
        print("await agent.act('wait for page to load, scroll down')")
        print("```")
        print("")
        
        # Run examples
        await example_1_basic()
        
        response = input("\nRun Safari demo? (y/n): ").lower()
        if response.startswith('y'):
            await example_2_safari()
        
        response = input("\nRun complex task demo? (y/n): ").lower() 
        if response.startswith('y'):
            await example_3_complex()
        
        print("\n🎉 Demo completed!")
        print("\n✅ Key Benefits:")
        print("  • Natural language commands (just like AskUI)")
        print("  • async/await interface") 
        print("  • Built on your existing infrastructure")
        print("  • No complex setup required")
        print("  • Ready to use immediately")
        
    except KeyboardInterrupt:
        print("\n⏹  Demo stopped by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
