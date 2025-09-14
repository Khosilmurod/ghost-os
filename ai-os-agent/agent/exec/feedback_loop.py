"""
Visual feedback loop system for AI OS Agent.
Enables the agent to observe screen changes and adapt its actions.
"""

import logging
import time
import threading
from typing import Optional, List, Dict, Any, Callable
import pyautogui
import cv2
import numpy as np
from PIL import Image
from dataclasses import dataclass
from enum import Enum

from ..planner.plan_schema import Plan, Action, PlanMetadata
from .visual import visual_feedback
from .executor import Executor

logger = logging.getLogger(__name__)

class FeedbackState(Enum):
    """States in the feedback loop"""
    PLANNING = "planning"
    EXECUTING = "executing" 
    OBSERVING = "observing"
    REPLANNING = "replanning"
    COMPLETED = "completed"
    FAILED = "failed"

@dataclass
class ScreenObservation:
    """Represents what the agent observes on screen"""
    screenshot: Image.Image
    timestamp: float
    text_elements: List[str]
    changed_regions: Optional[List[tuple]] = None
    confidence: float = 0.0
    
class VisualFeedbackAgent:
    """Agent that can execute tasks with visual feedback"""
    
    def __init__(self, anthropic_client=None, model: str = "claude-3-haiku-20240307"):
        self.state = FeedbackState.PLANNING
        self.executor = Executor()
        self.anthropic_client = anthropic_client
        self.model = model
        
        # Screen monitoring
        self.current_screenshot = None
        self.previous_screenshot = None
        self.monitoring = False
        self.monitor_thread = None
        
        # Task tracking
        self.current_task = ""
        self.original_plan = None
        self.executed_steps = []
        self.max_iterations = 20
        self.current_iteration = 0
        
        logger.info("Visual feedback agent initialized")
    
    def start_monitoring(self):
        """Start background screen monitoring"""
        if not self.monitoring:
            self.monitoring = True
            self.monitor_thread = threading.Thread(target=self._monitor_screen, daemon=True)
            self.monitor_thread.start()
            logger.info("Started screen monitoring")
    
    def stop_monitoring(self):
        """Stop background screen monitoring"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=2)
        logger.info("Stopped screen monitoring")
    
    def _monitor_screen(self):
        """Background thread that continuously monitors screen changes"""
        while self.monitoring:
            try:
                screenshot = visual_feedback.take_screenshot()
                if screenshot:
                    self.previous_screenshot = self.current_screenshot
                    self.current_screenshot = screenshot
                time.sleep(0.5)  # Monitor every 500ms
            except Exception as e:
                logger.error(f"Screen monitoring error: {e}")
                time.sleep(1)
    
    def observe_screen(self) -> Optional[ScreenObservation]:
        """Get current screen observation with analysis"""
        try:
            screenshot = visual_feedback.take_screenshot()
            if not screenshot:
                return None
            
            # Extract text elements using OCR
            text_elements = visual_feedback.get_screen_text() if hasattr(visual_feedback, 'get_screen_text') else []
            if isinstance(text_elements, str):
                text_elements = text_elements.split('\n')
            
            # Detect changes if we have previous screenshot
            changed_regions = None
            if self.previous_screenshot and self.current_screenshot:
                changed_regions = self._detect_changes(self.previous_screenshot, screenshot)
            
            observation = ScreenObservation(
                screenshot=screenshot,
                timestamp=time.time(),
                text_elements=[t.strip() for t in text_elements if t.strip()],
                changed_regions=changed_regions,
                confidence=0.8
            )
            
            logger.info(f"Screen observation: {len(observation.text_elements)} text elements found")
            return observation
            
        except Exception as e:
            logger.error(f"Screen observation error: {e}")
            return None
    
    def _detect_changes(self, img1: Image.Image, img2: Image.Image) -> List[tuple]:
        """Detect regions that changed between two screenshots"""
        try:
            # Convert to numpy arrays
            arr1 = np.array(img1.convert('RGB'))
            arr2 = np.array(img2.convert('RGB'))
            
            # Resize if needed
            if arr1.shape != arr2.shape:
                min_height = min(arr1.shape[0], arr2.shape[0])
                min_width = min(arr1.shape[1], arr2.shape[1])
                arr1 = arr1[:min_height, :min_width]
                arr2 = arr2[:min_height, :min_width]
            
            # Calculate difference
            diff = cv2.absdiff(arr1, arr2)
            gray_diff = cv2.cvtColor(diff, cv2.COLOR_RGB2GRAY)
            
            # Find contours of changed regions
            _, thresh = cv2.threshold(gray_diff, 30, 255, cv2.THRESH_BINARY)
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            changed_regions = []
            for contour in contours:
                x, y, w, h = cv2.boundingRect(contour)
                # Only include significant changes
                if w > 10 and h > 10:
                    changed_regions.append((x, y, x + w, y + h))
            
            return changed_regions[:5]  # Return top 5 changes
            
        except Exception as e:
            logger.error(f"Change detection error: {e}")
            return []
    
    def execute_task_with_feedback(self, task_description: str) -> bool:
        """Execute a task with continuous visual feedback"""
        logger.info(f"Starting feedback task: {task_description}")
        
        self.current_task = task_description
        self.current_iteration = 0
        self.state = FeedbackState.PLANNING
        self.executed_steps = []
        
        # Start monitoring
        self.start_monitoring()
        
        try:
            while (self.current_iteration < self.max_iterations and 
                   self.state not in [FeedbackState.COMPLETED, FeedbackState.FAILED]):
                
                self.current_iteration += 1
                logger.info(f"Feedback iteration {self.current_iteration}: {self.state}")
                
                if self.state == FeedbackState.PLANNING:
                    success = self._plan_next_actions()
                    if success:
                        self.state = FeedbackState.EXECUTING
                    else:
                        self.state = FeedbackState.FAILED
                
                elif self.state == FeedbackState.EXECUTING:
                    success = self._execute_current_plan()
                    if success:
                        self.state = FeedbackState.OBSERVING
                    else:
                        self.state = FeedbackState.REPLANNING
                
                elif self.state == FeedbackState.OBSERVING:
                    task_complete = self._observe_and_verify()
                    if task_complete:
                        self.state = FeedbackState.COMPLETED
                    else:
                        self.state = FeedbackState.REPLANNING
                
                elif self.state == FeedbackState.REPLANNING:
                    success = self._replan_based_on_observation()
                    if success:
                        self.state = FeedbackState.EXECUTING
                    else:
                        self.state = FeedbackState.FAILED
                
                # Small delay between iterations
                time.sleep(1)
            
            success = self.state == FeedbackState.COMPLETED
            logger.info(f"Feedback task {'completed' if success else 'failed'} after {self.current_iteration} iterations")
            
            return success
            
        finally:
            self.stop_monitoring()
    
    def _plan_next_actions(self) -> bool:
        """Create initial plan for the task"""
        try:
            # For now, use the existing planner
            from ..planner.planner import Planner
            
            planner = Planner(model=self.model)
            success, plan, error = planner.make_plan(self.current_task)
            
            if success and plan:
                self.original_plan = plan
                logger.info(f"Generated plan with {len(plan.steps)} steps")
                return True
            else:
                logger.error(f"Planning failed: {error}")
                return False
                
        except Exception as e:
            logger.error(f"Planning error: {e}")
            return False
    
    def _execute_current_plan(self) -> bool:
        """Execute the current plan step by step"""
        try:
            if not self.original_plan:
                return False
            
            # Execute plan with visual feedback
            result = self.executor.execute_plan(self.original_plan, mode="apply")
            
            # Track executed steps
            self.executed_steps.extend(result.step_results)
            
            logger.info(f"Executed plan: {result.success}, {len(result.step_results)} steps")
            return result.success
            
        except Exception as e:
            logger.error(f"Execution error: {e}")
            return False
    
    def _observe_and_verify(self) -> bool:
        """Observe screen and check if task is complete"""
        try:
            # Wait for screen to update
            time.sleep(2)
            
            observation = self.observe_screen()
            if not observation:
                return False
            
            # Simple completion check - look for success indicators
            success_indicators = self._check_task_completion(observation)
            
            if success_indicators:
                logger.info("Task appears to be completed based on screen observation")
                return True
            
            # Check for error states
            error_indicators = self._check_for_errors(observation)
            if error_indicators:
                logger.warning("Error indicators detected on screen")
                return False
            
            logger.info("Task not yet complete, continuing...")
            return False
            
        except Exception as e:
            logger.error(f"Observation error: {e}")
            return False
    
    def _check_task_completion(self, observation: ScreenObservation) -> bool:
        """Check if the task appears to be completed"""
        # Look for success indicators based on task type
        text_lower = ' '.join(observation.text_elements).lower()
        
        # Calendar task completion indicators
        if 'calendar' in self.current_task.lower():
            return any(indicator in text_lower for indicator in [
                'event created', 'saved', 'meeting', 'tomorrow', 'scheduled'
            ])
        
        # General success indicators
        success_indicators = ['success', 'completed', 'done', 'saved', 'created']
        return any(indicator in text_lower for indicator in success_indicators)
    
    def _check_for_errors(self, observation: ScreenObservation) -> bool:
        """Check if there are error indicators on screen"""
        text_lower = ' '.join(observation.text_elements).lower()
        
        error_indicators = ['error', 'failed', 'problem', 'unable', 'not found']
        return any(indicator in text_lower for indicator in error_indicators)
    
    def _replan_based_on_observation(self) -> bool:
        """Create a new plan based on current screen state"""
        try:
            observation = self.observe_screen()
            if not observation:
                return False
            
            # Create context-aware replanning prompt
            current_context = f"""
            Original task: {self.current_task}
            
            Current screen shows:
            - Text elements: {observation.text_elements[:10]}  # First 10 elements
            - Executed steps so far: {len(self.executed_steps)}
            
            What should I do next to complete this task?
            """
            
            # Use the planner with context
            from ..planner.planner import Planner
            
            planner = Planner(model=self.model)
            success, plan, error = planner.make_plan(current_context)
            
            if success and plan:
                self.original_plan = plan
                logger.info(f"Replanned with {len(plan.steps)} new steps")
                return True
            else:
                logger.error(f"Replanning failed: {error}")
                return False
                
        except Exception as e:
            logger.error(f"Replanning error: {e}")
            return False


# Convenience function
def execute_task_with_feedback(task_description: str, anthropic_client=None) -> bool:
    """Execute a task with visual feedback loop"""
    agent = VisualFeedbackAgent(anthropic_client=anthropic_client)
    return agent.execute_task_with_feedback(task_description)
