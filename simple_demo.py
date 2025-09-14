#!/usr/bin/env python3
"""
Simple AI Agent Demo - AskUI Style Interface
Direct test without complex imports
"""

import asyncio
import logging
import pyautogui
import time

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SimpleVisionAgent:
    """
    Simple Vision Agent with natural language commands
    Inspired by AskUI's interface but using basic pyautogui
    """
    
    def __init__(self):
        # Configure pyautogui
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.5
        logger.info("SimpleVisionAgent initialized")
    
    async def act(self, command: str) -> bool:
        """
        Execute a natural language UI command
        
        Args:
            command: Natural language description of action
            
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Executing: {command}")
            command_lower = command.lower()
            
            if "screenshot" in command_lower or "capture" in command_lower:
                screenshot = pyautogui.screenshot()
                if screenshot:
                    screenshot.save("/tmp/screenshot.png")
                    logger.info("Screenshot saved to /tmp/screenshot.png")
                    return True
                return False
                
            elif "type" in command_lower and ("'" in command or '"' in command):
                # Extract text to type
                if "'" in command:
                    text = command.split("'")[1]
                elif '"' in command:
                    text = command.split('"')[1]
                else:
                    return False
                pyautogui.typewrite(text)
                return True
                
            elif "press" in command_lower:
                # Handle keyboard shortcuts
                if "enter" in command_lower:
                    pyautogui.press('enter')
                elif "cmd+q" in command_lower:
                    pyautogui.hotkey('cmd', 'q')
                elif "cmd+space" in command_lower or "spotlight" in command_lower:
                    pyautogui.hotkey('cmd', 'space')
                elif "cmd+l" in command_lower:
                    pyautogui.hotkey('cmd', 'l')
                elif "cmd+tab" in command_lower:
                    pyautogui.hotkey('cmd', 'tab')
                return True
                
            elif "open" in command_lower:
                # Handle app opening via Spotlight
                if "spotlight" in command_lower or "search" in command_lower:
                    pyautogui.hotkey('cmd', 'space')
                    time.sleep(0.5)
                    return True
                else:
                    # Try to extract app name and open it
                    words = command_lower.split()
                    for i, word in enumerate(words):
                        if word == "open" and i + 1 < len(words):
                            app_name = words[i + 1]
                            pyautogui.hotkey('cmd', 'space')
                            time.sleep(0.5)
                            pyautogui.typewrite(app_name)
                            time.sleep(0.5)
                            pyautogui.press('enter')
                            return True
                return False
                
            elif "wait" in command_lower:
                # Wait for specified time or default
                wait_time = 2
                if "second" in command_lower:
                    # Try to extract number
                    words = command_lower.split()
                    for word in words:
                        if word.isdigit():
                            wait_time = int(word)
                            break
                time.sleep(wait_time)
                return True
                
            elif "scroll" in command_lower:
                if "down" in command_lower:
                    pyautogui.scroll(-3)
                elif "up" in command_lower:
                    pyautogui.scroll(3)
                return True
                
            else:
                logger.warning(f"Unsupported command: {command}")
                return False
                
        except Exception as e:
            logger.error(f"Error executing '{command}': {e}")
            return False

async def basic_demo():
    """Basic demo showing natural language UI actions"""
    print("🎬 Simple Vision Agent Demo - Basic Actions")
    print("=" * 50)
    
    agent = SimpleVisionAgent()
    
    # Basic screenshot
    print("\n📸 Taking screenshot...")
    success = await agent.act("take a screenshot")
    print(f"Result: {'✅ Success' if success else '❌ Failed'}")
    
    # Open Calculator
    print("\n🧮 Opening Calculator...")
    await agent.act("open spotlight search")
    await asyncio.sleep(1)
    await agent.act("type 'calculator'")
    await agent.act("press enter")
    await asyncio.sleep(2)
    
    # Close Calculator  
    print("\n🔚 Closing Calculator...")
    await agent.act("press cmd+q")
    
    print("\n✅ Basic demo completed!")

async def safari_demo():
    """Demo with Safari navigation"""
    print("\n🎬 Simple Vision Agent Demo - Safari Navigation")
    print("=" * 50)
    
    agent = SimpleVisionAgent()
    
    # Open Safari
    print("\n🌐 Opening Safari...")
    await agent.act("open safari")
    await asyncio.sleep(3)
    
    # Navigate to Google
    print("\n🔍 Navigating to Google...")
    await agent.act("press cmd+l")  # Focus address bar
    await asyncio.sleep(1)
    await agent.act("type 'google.com'")
    await agent.act("press enter")
    await asyncio.sleep(3)
    
    # Scroll
    print("\n📜 Scrolling page...")
    await agent.act("scroll down")
    await asyncio.sleep(1)
    await agent.act("scroll up")
    
    # Close Safari
    print("\n🔚 Closing Safari...")
    await agent.act("press cmd+q")
    
    print("\n✅ Safari demo completed!")

async def main():
    """Main demo function"""
    print("🚀 Simple Vision Agent - Natural Language UI Automation")
    print("AskUI-style interface using your existing infrastructure")
    print("=" * 65)
    
    try:
        await basic_demo()
        
        response = input("\nRun Safari demo? (y/n): ")
        if response.lower().startswith('y'):
            await safari_demo()
        
        print("\n🎉 Demo completed successfully!")
        print("\n💡 How to use this in your code:")
        print("```python")
        print("agent = SimpleVisionAgent()")
        print("await agent.act('open spotlight search')")
        print("await agent.act('type \"calculator\"')")
        print("await agent.act('press enter')")
        print("await agent.act('wait 2 seconds')")
        print("await agent.act('press cmd+q')")
        print("```")
        
    except KeyboardInterrupt:
        print("\n⏹  Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
