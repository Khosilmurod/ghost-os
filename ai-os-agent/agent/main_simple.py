"""
Simplified AI OS Agent - Main Interface
AskUI-style natural language automation
"""

import asyncio
import logging
import pyautogui
import time
from typing import List, Optional
from dataclasses import dataclass

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class SimpleAction:
    """A simple natural language action"""
    command: str
    description: str
    wait_after: float = 0.5

class VisionAgent:
    """
    Simplified Vision Agent - AskUI Style Interface
    Natural language UI automation
    """
    
    def __init__(self):
        # Configure pyautogui for safety
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.3
        logger.info("VisionAgent initialized")
    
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
            command_lower = command.lower().strip()
            
            # Screenshot commands
            if "screenshot" in command_lower or "capture" in command_lower:
                screenshot = pyautogui.screenshot()
                if screenshot:
                    screenshot.save("/tmp/latest_screenshot.png")
                    logger.info("Screenshot saved")
                    return True
                return False
            
            # Typing commands
            elif "type" in command_lower and ("'" in command or '"' in command):
                # Extract text to type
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
                    pyautogui.typewrite(text)
                    return True
                return False
            
            # Keyboard shortcuts and presses
            elif "press" in command_lower:
                if "enter" in command_lower:
                    pyautogui.press('enter')
                elif "cmd+q" in command_lower or "quit" in command_lower:
                    pyautogui.hotkey('cmd', 'q')
                elif "cmd+space" in command_lower or "spotlight" in command_lower:
                    pyautogui.hotkey('cmd', 'space')
                elif "cmd+l" in command_lower:
                    pyautogui.hotkey('cmd', 'l')
                elif "cmd+n" in command_lower:
                    pyautogui.hotkey('cmd', 'n')
                elif "cmd+tab" in command_lower:
                    pyautogui.hotkey('cmd', 'tab')
                elif "tab" in command_lower:
                    pyautogui.press('tab')
                elif "space" in command_lower:
                    pyautogui.press('space')
                elif "escape" in command_lower:
                    pyautogui.press('escape')
                return True
            
            # App opening commands
            elif "open" in command_lower:
                if "spotlight" in command_lower:
                    pyautogui.hotkey('cmd', 'space')
                    return True
                
                # Extract app name and open via Spotlight
                words = command_lower.replace(",", " ").split()
                app_name = None
                
                # Look for app name after "open"
                for i, word in enumerate(words):
                    if word == "open" and i + 1 < len(words):
                        app_name = words[i + 1]
                        break
                
                if app_name:
                    pyautogui.hotkey('cmd', 'space')  # Open Spotlight
                    await asyncio.sleep(0.8)
                    pyautogui.typewrite(app_name)
                    await asyncio.sleep(0.5)
                    pyautogui.press('enter')
                    return True
                return False
            
            # Clicking commands
            elif "click" in command_lower:
                # For now, just click center of screen as placeholder
                # In a full implementation, this would use OCR to find text/buttons
                screen_width, screen_height = pyautogui.size()
                pyautogui.click(screen_width // 2, screen_height // 2)
                return True
            
            # Wait commands
            elif "wait" in command_lower:
                wait_time = 2  # Default wait
                
                # Try to extract wait time
                words = command_lower.split()
                for word in words:
                    if word.replace(".", "").isdigit():
                        wait_time = float(word)
                        break
                
                await asyncio.sleep(wait_time)
                return True
            
            # Scrolling commands
            elif "scroll" in command_lower:
                if "down" in command_lower:
                    pyautogui.scroll(-3)
                elif "up" in command_lower:
                    pyautogui.scroll(3)
                else:
                    pyautogui.scroll(-3)  # Default to scroll down
                return True
            
            # Navigation commands
            elif "navigate to" in command_lower or "go to" in command_lower:
                # Focus address bar and type URL
                pyautogui.hotkey('cmd', 'l')
                await asyncio.sleep(0.5)
                
                # Extract URL
                words = command_lower.replace("navigate to", "").replace("go to", "").strip()
                if words:
                    pyautogui.typewrite(words)
                    pyautogui.press('enter')
                    return True
                return False
            
            else:
                logger.warning(f"Unknown command: {command}")
                return False
                
        except Exception as e:
            logger.error(f"Error executing '{command}': {e}")
            return False
    
    def act_sync(self, command: str) -> bool:
        """Synchronous version of act()"""
        return asyncio.run(self.act(command))

class SimpleTaskExecutor:
    """Execute high-level tasks using VisionAgent"""
    
    def __init__(self):
        self.agent = VisionAgent()
        logger.info("SimpleTaskExecutor initialized")
    
    async def execute_task(self, task: str) -> bool:
        """
        Execute a high-level task by breaking it into simple actions
        
        Args:
            task: High-level task description
            
        Returns:
            True if task completed successfully
        """
        logger.info(f"Starting task: {task}")
        
        # Generate action plan
        actions = self._plan_task(task)
        
        # Execute each action
        success_count = 0
        for i, action in enumerate(actions, 1):
            logger.info(f"Step {i}/{len(actions)}: {action.description}")
            
            success = await self.agent.act(action.command)
            if success:
                success_count += 1
                if action.wait_after > 0:
                    await asyncio.sleep(action.wait_after)
            else:
                logger.warning(f"Step {i} failed: {action.command}")
        
        success_rate = success_count / len(actions) if actions else 0
        logger.info(f"Task completed: {success_count}/{len(actions)} steps successful ({success_rate*100:.1f}%)")
        
        return success_rate >= 0.8  # Consider successful if 80%+ of steps work
    
    def _plan_task(self, task: str) -> List[SimpleAction]:
        """Generate action plan for a task"""
        task_lower = task.lower()
        actions = []
        
        # Calculator tasks
        if "calculator" in task_lower:
            actions = [
                SimpleAction("open calculator", "Open Calculator app", 2.0),
            ]
            
            if "compute" in task_lower or "calculate" in task_lower:
                # Try to extract math expression
                import re
                math_match = re.search(r'(\d+\s*[+\-*/]\s*\d+)', task)
                if math_match:
                    expression = math_match.group(1).replace(" ", "")
                    for char in expression:
                        actions.append(
                            SimpleAction(f"type '{char}'", f"Type {char}", 0.2)
                        )
                    actions.append(
                        SimpleAction("press enter", "Calculate result", 1.0)
                    )
        
        # Web browsing tasks
        elif any(word in task_lower for word in ["google", "safari", "web", "website"]):
            actions = [
                SimpleAction("open safari", "Open Safari", 3.0),
            ]
            
            if "google" in task_lower:
                actions.extend([
                    SimpleAction("press cmd+l", "Focus address bar", 1.0),
                    SimpleAction("type 'google.com'", "Type Google URL", 1.0),
                    SimpleAction("press enter", "Navigate to Google", 3.0),
                ])
                
                if "search" in task_lower:
                    # Try to extract search query
                    search_terms = task_lower.replace("search for", "").replace("google", "").strip()
                    if search_terms:
                        actions.append(
                            SimpleAction(f"type '{search_terms}'", f"Search for {search_terms}", 1.0)
                        )
                        actions.append(
                            SimpleAction("press enter", "Execute search", 2.0)
                        )
        
        # Calendar tasks
        elif "calendar" in task_lower:
            actions = [
                SimpleAction("open calendar", "Open Calendar", 3.0),
            ]
            
            if "event" in task_lower:
                actions.extend([
                    SimpleAction("press cmd+n", "Create new event", 1.0),
                ])
                
                if "meeting" in task_lower:
                    actions.append(
                        SimpleAction("type 'Meeting'", "Enter event title", 1.0)
                    )
        
        # System tasks
        elif "system preferences" in task_lower:
            actions = [
                SimpleAction("open system preferences", "Open System Preferences", 3.0),
            ]
        
        # Screenshot tasks
        elif "screenshot" in task_lower:
            actions = [
                SimpleAction("take a screenshot", "Capture screen", 1.0),
            ]
        
        # Default
        else:
            actions = [
                SimpleAction("take a screenshot", "Take screenshot to assess current state", 1.0),
            ]
        
        return actions

# Example usage functions
async def demo_calculator():
    """Demo: Calculator automation"""
    executor = SimpleTaskExecutor()
    await executor.execute_task("Open calculator and compute 25 * 4")

async def demo_safari():
    """Demo: Safari automation"""  
    executor = SimpleTaskExecutor()
    await executor.execute_task("Open Safari and go to Google")

async def main():
    """Main demo function"""
    print("🚀 Simplified AI OS Agent")
    print("AskUI-style natural language automation")
    print("=" * 50)
    
    try:
        # Direct VisionAgent usage
        print("\n🎯 Direct VisionAgent Demo:")
        agent = VisionAgent()
        
        await agent.act("take a screenshot")
        await agent.act("open calculator")
        await agent.act("wait 2")
        await agent.act("press cmd+q")
        
        print("\n🎯 Task Executor Demo:")
        executor = SimpleTaskExecutor()
        
        await executor.execute_task("Open calculator")
        await asyncio.sleep(1)
        await executor.execute_task("Take a screenshot")
        
        print("\n✅ All demos completed!")
        
    except KeyboardInterrupt:
        print("\n⏹  Demo interrupted")
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
