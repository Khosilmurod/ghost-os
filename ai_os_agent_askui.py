#!/usr/bin/env python3
"""
AI OS Agent with AskUI-Style Interface
Complete integration with natural language task execution
"""

import asyncio
import logging
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from askui_vision_agent import VisionAgent

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class Task:
    """Represents a high-level task"""
    description: str
    steps: List[str]
    estimated_time: int  # seconds
    priority: str = "normal"  # low, normal, high

@dataclass
class TaskResult:
    """Result of task execution"""
    task: Task
    success: bool
    execution_time: float
    steps_completed: int
    total_steps: int
    error_message: Optional[str] = None
    screenshots: Optional[List[str]] = None

class TaskPlanner:
    """
    Converts high-level tasks into step-by-step instructions
    """
    
    def __init__(self):
        self.task_templates = {
            "calculator": [
                "open calculator",
                "wait 2"
            ],
            "web_search": [
                "open safari",
                "wait 3",
                "press cmd+l",
                "type '{query}'",
                "press enter",
                "wait 3"
            ],
            "google_search": [
                "open safari",
                "wait 3", 
                "press cmd+l",
                "type 'google.com'",
                "press enter",
                "wait 3",
                "type '{query}'",
                "press enter"
            ],
            "calendar_event": [
                "open calendar",
                "wait 3",
                "press cmd+n",
                "type '{event_title}'",
                "press tab",
                "type '{event_date}'"
            ],
            "email": [
                "open mail",
                "wait 3",
                "press cmd+n",
                "type '{recipient}'",
                "press tab",
                "type '{subject}'",
                "press tab",
                "type '{body}'"
            ]
        }
    
    def plan_task(self, description: str, **params) -> Task:
        """
        Create a task plan from description
        
        Args:
            description: High-level task description
            **params: Parameters to substitute in templates
            
        Returns:
            Task object with planned steps
        """
        desc_lower = description.lower()
        
        # Match to template
        if "calculator" in desc_lower:
            steps = self.task_templates["calculator"]
            estimated_time = 10
            
        elif "google" in desc_lower and "search" in desc_lower:
            template = self.task_templates["google_search"]
            query = params.get("query", "python programming")
            steps = [step.format(query=query) for step in template]
            estimated_time = 20
            
        elif "safari" in desc_lower or "website" in desc_lower:
            template = self.task_templates["web_search"] 
            query = params.get("query", params.get("url", "apple.com"))
            steps = [step.format(query=query) for step in template]
            estimated_time = 15
            
        elif "calendar" in desc_lower and "event" in desc_lower:
            template = self.task_templates["calendar_event"]
            event_title = params.get("title", "Meeting")
            event_date = params.get("date", "tomorrow at 2pm")
            steps = [step.format(event_title=event_title, event_date=event_date) for step in template]
            estimated_time = 25
            
        elif "email" in desc_lower:
            template = self.task_templates["email"]
            recipient = params.get("recipient", "example@email.com")
            subject = params.get("subject", "Hello")
            body = params.get("body", "This is a test email.")
            steps = [step.format(recipient=recipient, subject=subject, body=body) for step in template]
            estimated_time = 30
            
        else:
            # Fallback: try to break down the description
            steps = self._parse_natural_description(description)
            estimated_time = len(steps) * 5
        
        return Task(
            description=description,
            steps=steps,
            estimated_time=estimated_time
        )
    
    def _parse_natural_description(self, description: str) -> List[str]:
        """Parse natural language description into steps"""
        # Simple parsing - in a full implementation, this would use NLP
        steps = []
        
        if "open" in description.lower():
            # Extract what to open
            words = description.lower().split()
            for i, word in enumerate(words):
                if word == "open" and i + 1 < len(words):
                    app = words[i + 1]
                    steps.append(f"open {app}")
                    break
        
        if "type" in description.lower():
            # This is a simplified extraction
            steps.append("take screenshot")  # Placeholder
            
        if not steps:
            steps = ["take screenshot"]  # Default fallback
            
        return steps

class AITOSAgent:
    """
    Main AI OS Agent with AskUI-style interface
    """
    
    def __init__(self):
        self.vision_agent = VisionAgent()
        self.planner = TaskPlanner()
        self.execution_history: List[TaskResult] = []
        logger.info("AI OS Agent initialized")
    
    async def execute_task(self, description: str, **params) -> TaskResult:
        """
        Execute a high-level task
        
        Args:
            description: Natural language task description
            **params: Task parameters
            
        Returns:
            TaskResult with execution details
        """
        start_time = datetime.now()
        logger.info(f"🎯 Starting task: {description}")
        
        # Plan the task
        task = self.planner.plan_task(description, **params)
        logger.info(f"📋 Planned {len(task.steps)} steps, estimated {task.estimated_time}s")
        
        # Execute steps
        steps_completed = 0
        success = True
        error_message = None
        
        try:
            for i, step in enumerate(task.steps, 1):
                logger.info(f"🔄 Step {i}/{len(task.steps)}: {step}")
                
                step_success = await self.vision_agent.act(step)
                if step_success:
                    steps_completed += 1
                    logger.info(f"✅ Step {i} completed")
                else:
                    logger.warning(f"⚠️ Step {i} failed: {step}")
                    success = False
                    error_message = f"Step {i} failed: {step}"
                    # Continue with other steps instead of breaking
                
                # Small delay between steps
                await asyncio.sleep(0.5)
                
        except Exception as e:
            logger.error(f"💥 Task execution error: {e}")
            success = False
            error_message = str(e)
        
        # Calculate execution time
        execution_time = (datetime.now() - start_time).total_seconds()
        
        # Create result
        result = TaskResult(
            task=task,
            success=success and steps_completed > 0,
            execution_time=execution_time,
            steps_completed=steps_completed,
            total_steps=len(task.steps),
            error_message=error_message
        )
        
        # Store in history
        self.execution_history.append(result)
        
        # Log result
        if result.success:
            logger.info(f"✅ Task completed: {steps_completed}/{len(task.steps)} steps in {execution_time:.1f}s")
        else:
            logger.error(f"❌ Task failed: {steps_completed}/{len(task.steps)} steps in {execution_time:.1f}s")
            if error_message:
                logger.error(f"Error: {error_message}")
        
        return result
    
    async def act(self, instruction: str) -> bool:
        """
        Direct AskUI-style interface (delegates to VisionAgent)
        
        Args:
            instruction: Natural language instruction
            
        Returns:
            True if successful
        """
        return await self.vision_agent.act(instruction)
    
    def get_execution_summary(self) -> Dict[str, Any]:
        """Get summary of all executed tasks"""
        if not self.execution_history:
            return {"total_tasks": 0, "success_rate": 0.0}
        
        total_tasks = len(self.execution_history)
        successful_tasks = sum(1 for result in self.execution_history if result.success)
        success_rate = successful_tasks / total_tasks
        
        total_time = sum(result.execution_time for result in self.execution_history)
        avg_time = total_time / total_tasks
        
        return {
            "total_tasks": total_tasks,
            "successful_tasks": successful_tasks,
            "success_rate": success_rate,
            "total_execution_time": total_time,
            "average_execution_time": avg_time,
            "recent_tasks": [
                {
                    "description": result.task.description,
                    "success": result.success,
                    "execution_time": result.execution_time,
                    "steps_completed": f"{result.steps_completed}/{result.total_steps}"
                }
                for result in self.execution_history[-5:]  # Last 5 tasks
            ]
        }

# Example usage and demos
async def demo_calculator():
    """Demo: Calculator task"""
    agent = AITOSAgent()
    result = await agent.execute_task("Open calculator app")
    return result

async def demo_web_search():
    """Demo: Web search task"""
    agent = AITOSAgent()
    result = await agent.execute_task(
        "Search Google for python programming",
        query="python programming tutorials"
    )
    return result

async def demo_direct_commands():
    """Demo: Direct AskUI-style commands"""
    agent = AITOSAgent()
    
    # Direct commands (just like AskUI)
    await agent.act("open spotlight, type 'calculator', press enter")
    await agent.act("wait 2")
    await agent.act("press cmd+q")
    
    return True

async def demo_complex_workflow():
    """Demo: Complex multi-task workflow"""
    agent = AITOSAgent()
    
    # Execute multiple related tasks
    tasks = [
        "Open calculator",
        "Search Google for AI automation",
        "Open calendar and create event"
    ]
    
    results = []
    for task in tasks:
        result = await agent.execute_task(task)
        results.append(result)
        await asyncio.sleep(2)  # Pause between tasks
    
    return results

async def main():
    """Main demo function"""
    print("🚀 AI OS Agent with AskUI-Style Interface")
    print("Natural Language Task Execution")
    print("=" * 50)
    
    print("Available demos:")
    print("1. Calculator task")
    print("2. Web search task") 
    print("3. Direct AskUI commands")
    print("4. Complex workflow")
    
    choice = input("Choose demo (1-4): ").strip()
    
    try:
        if choice == "1":
            print("\n🧮 Calculator Demo")
            result = await demo_calculator()
            print(f"Result: {'✅ Success' if result.success else '❌ Failed'}")
            
        elif choice == "2":
            print("\n🌐 Web Search Demo")
            result = await demo_web_search()
            print(f"Result: {'✅ Success' if result.success else '❌ Failed'}")
            
        elif choice == "3":
            print("\n🎯 Direct Commands Demo")
            await demo_direct_commands()
            print("✅ Direct commands completed")
            
        elif choice == "4":
            print("\n🔄 Complex Workflow Demo")
            results = await demo_complex_workflow()
            successful = sum(1 for r in results if r.success)
            print(f"✅ Workflow completed: {successful}/{len(results)} tasks successful")
            
        else:
            print("Invalid choice, running calculator demo...")
            result = await demo_calculator()
            print(f"Result: {'✅ Success' if result.success else '❌ Failed'}")
        
        print("\n🎯 Usage Examples:")
        print("```python")
        print("from ai_os_agent_askui import AITOSAgent")
        print("")
        print("# High-level tasks")
        print("agent = AITOSAgent()")
        print("await agent.execute_task('Open calculator')")
        print("await agent.execute_task('Search Google for python', query='python tutorials')")
        print("")
        print("# Direct AskUI-style commands")
        print("await agent.act('open spotlight, type safari, press enter')")
        print("await agent.act('wait 3, press cmd+l, type google.com, press enter')")
        print("```")
        
    except KeyboardInterrupt:
        print("\n⏹ Demo interrupted by user")
    except Exception as e:
        print(f"\n💥 Demo error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
