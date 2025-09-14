"""
Simplified AI OS Agent Planner
Generates natural language commands for SimpleVisionAgent
"""

import logging
from typing import List, Tuple, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class SimpleAction:
    """A simple natural language action"""
    command: str
    description: str
    wait_after: float = 0.5  # Seconds to wait after action

class SimplePlanner:
    """
    Simplified planner that converts high-level tasks into 
    natural language commands for SimpleVisionAgent
    """
    
    def __init__(self):
        logger.info("SimplePlanner initialized")
        
    def plan(self, task: str) -> List[SimpleAction]:
        """
        Convert a high-level task into simple natural language commands
        
        Args:
            task: High-level task description
            
        Returns:
            List of SimpleAction commands
        """
        task_lower = task.lower()
        actions = []
        
        # Calculator tasks
        if "calculator" in task_lower:
            if "open" in task_lower:
                actions = [
                    SimpleAction("open spotlight search", "Open Spotlight search"),
                    SimpleAction("type 'calculator'", "Type Calculator app name", 1.0),
                    SimpleAction("press enter", "Press Enter to open", 2.0),
                ]
            
        # Safari/Browser tasks
        elif any(word in task_lower for word in ["safari", "browser", "web", "website", "google"]):
            actions = [
                SimpleAction("open safari", "Open Safari browser", 3.0),
            ]
            
            # If specific website mentioned
            if "google" in task_lower:
                actions.extend([
                    SimpleAction("press cmd+l", "Focus address bar", 1.0),
                    SimpleAction("type 'google.com'", "Type Google URL", 1.0),
                    SimpleAction("press enter", "Navigate to Google", 3.0),
                ])
                
            # If scroll mentioned  
            if "scroll" in task_lower:
                actions.append(
                    SimpleAction("scroll down", "Scroll down the page", 1.0)
                )
                
        # Calendar tasks
        elif "calendar" in task_lower:
            actions = [
                SimpleAction("open calendar", "Open Calendar app", 3.0),
            ]
            
            if "event" in task_lower or "meeting" in task_lower:
                actions.extend([
                    SimpleAction("press cmd+n", "Create new event", 1.0),
                    SimpleAction("type 'Meeting'", "Enter event title", 1.0),
                    SimpleAction("press tab", "Move to next field", 0.5),
                ])
                
        # System Preferences
        elif "system preferences" in task_lower or "settings" in task_lower:
            actions = [
                SimpleAction("open system preferences", "Open System Preferences", 3.0),
            ]
            
            if "display" in task_lower:
                actions.append(
                    SimpleAction("type 'display'", "Search for Display settings", 1.0)
                )
                
        # File operations
        elif "finder" in task_lower or "file" in task_lower:
            actions = [
                SimpleAction("open finder", "Open Finder", 2.0),
            ]
            
        # Screenshot tasks
        elif "screenshot" in task_lower or "capture" in task_lower:
            actions = [
                SimpleAction("take a screenshot", "Capture screen", 1.0),
            ]
            
        # Generic app opening
        elif "open" in task_lower:
            # Extract app name
            words = task_lower.split()
            app_name = None
            for i, word in enumerate(words):
                if word == "open" and i + 1 < len(words):
                    app_name = words[i + 1]
                    break
                    
            if app_name:
                actions = [
                    SimpleAction(f"open {app_name}", f"Open {app_name} app", 2.0),
                ]
            else:
                actions = [
                    SimpleAction("open spotlight search", "Open Spotlight search"),
                ]
                
        # Default fallback
        else:
            logger.warning(f"No specific plan for task: {task}")
            actions = [
                SimpleAction("take a screenshot", "Take screenshot to see current state", 1.0),
            ]
            
        logger.info(f"Generated {len(actions)} actions for task: {task}")
        return actions
    
    def plan_with_ai(self, task: str, context: str = "") -> List[SimpleAction]:
        """
        Future: Use AI to generate more sophisticated plans
        For now, falls back to rule-based planning
        """
        return self.plan(task)
