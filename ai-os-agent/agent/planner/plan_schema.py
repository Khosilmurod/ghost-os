"""Pydantic models for action plans."""

from typing import Literal, Optional, Union, List
from pydantic import BaseModel, Field, validator
import os

ActionType = Literal[
    "open_app",
    "focus_app", 
    "new_tab",
    "open_url",
    "type_text",
    "key",
    "rename_file",
    "move_file",
    "wait",
    # Visual actions
    "take_screenshot",
    "find_text",
    "click_text",
    "find_image", 
    "click_image",
    "wait_for_text",
    "move_mouse",
    "click_at"
]

RiskLevel = Literal["low", "medium", "high"]


class Action(BaseModel):
    """Single action in a plan."""
    action: ActionType
    
    # App actions
    app_name: Optional[str] = None
    
    # URL action
    url: Optional[str] = None
    
    # Text/key actions  
    text: Optional[str] = None
    key_combo: Optional[str] = None
    
    # File actions
    source_path: Optional[str] = None
    target_path: Optional[str] = None
    filename: Optional[str] = None
    
    # Wait action
    duration: Optional[str] = None
    
    # Visual actions
    screenshot_path: Optional[str] = None
    x: Optional[int] = None
    y: Optional[int] = None
    confidence: Optional[float] = None
    timeout: Optional[float] = None
    button: Optional[str] = None
    image_path: Optional[str] = None
    
    @validator('app_name')
    def validate_app_name(cls, v, values):
        if values.get('action') in ['open_app', 'focus_app'] and not v:
            raise ValueError(f"app_name required for {values.get('action')}")
        return v
    
    @validator('url')
    def validate_url(cls, v, values):
        if values.get('action') == 'open_url' and not v:
            raise ValueError("url required for open_url action")
        return v
        
    @validator('text')
    def validate_text(cls, v, values):
        if values.get('action') == 'type_text' and not v:
            raise ValueError("text required for type_text action")
        return v
        
    @validator('key_combo')
    def validate_key_combo(cls, v, values):
        if values.get('action') == 'key' and not v:
            raise ValueError("key_combo required for key action")
        return v
        
    @validator('source_path')
    def validate_source_path(cls, v, values):
        action = values.get('action')
        if action in ['rename_file', 'move_file'] and not v:
            raise ValueError(f"source_path required for {action}")
        return v
        
    @validator('target_path')
    def validate_target_path(cls, v, values):
        action = values.get('action')
        if action in ['rename_file', 'move_file'] and not v:
            raise ValueError(f"target_path required for {action}")
        return v
        
    @validator('duration')
    def validate_duration(cls, v, values):
        if values.get('action') == 'wait' and not v:
            raise ValueError("duration required for wait action")
        return v
        
    def get_description(self) -> str:
        """Human-readable description of the action."""
        action = self.action
        
        if action == "open_app":
            return f"Open {self.app_name}"
        elif action == "focus_app":
            return f"Focus {self.app_name}"
        elif action == "new_tab":
            return "Open new tab"
        elif action == "open_url":
            return f"Navigate to {self.url}"
        elif action == "type_text":
            text = self.text or ""
            return f"Type: {text[:50]}{'...' if len(text) > 50 else ''}"
        elif action == "key":
            return f"Press {self.key_combo}"
        elif action == "rename_file":
            src = os.path.basename(self.source_path or "")
            dst = os.path.basename(self.target_path or "")
            return f"Rename {src} → {dst}"
        elif action == "move_file":
            src = os.path.basename(self.source_path or "")
            return f"Move {src} → {self.target_path}"
        elif action == "wait":
            return f"Wait {self.duration}"
        elif action == "take_screenshot":
            path = self.screenshot_path or "default location"
            return f"Take screenshot → {path}"
        elif action == "find_text":
            return f"Find text: {self.text}"
        elif action == "click_text":
            return f"Click on text: {self.text}"
        elif action == "find_image":
            img = os.path.basename(self.image_path or "")
            return f"Find image: {img}"
        elif action == "click_image":
            img = os.path.basename(self.image_path or "")
            return f"Click on image: {img}"
        elif action == "wait_for_text":
            return f"Wait for text: {self.text}"
        elif action == "move_mouse":
            return f"Move mouse to ({self.x}, {self.y})"
        elif action == "click_at":
            return f"Click at ({self.x}, {self.y})"
        else:
            return f"Unknown action: {action}"


class PlanMetadata(BaseModel):
    """Metadata about the plan."""
    intent: str = Field(..., description="What the user wants to accomplish")
    risk_level: RiskLevel = Field(default="low", description="Risk assessment")
    estimated_duration: Optional[str] = None
    requires_confirmation: bool = Field(default=False)
    

class Plan(BaseModel):
    """Complete execution plan."""
    steps: List[Action] = Field(..., min_items=1, max_items=15)
    metadata: PlanMetadata
    
    @validator('steps')
    def validate_steps(cls, v):
        if len(v) > 15:
            raise ValueError("Plan cannot exceed 15 steps")
        if len(v) == 0:
            raise ValueError("Plan must have at least 1 step")
        return v
        
    def get_summary(self) -> str:
        """Get a summary of the plan."""
        step_count = len(self.steps)
        return f"{self.metadata.intent} ({step_count} steps, {self.metadata.risk_level} risk)"
        
    def get_step_descriptions(self) -> List[str]:
        """Get human-readable descriptions of all steps."""
        return [f"{i+1}. {step.get_description()}" for i, step in enumerate(self.steps)]


class ValidationResult(BaseModel):
    """Result of plan validation."""
    valid: bool
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    
    def add_error(self, message: str):
        """Add an error message."""
        self.errors.append(message)
        self.valid = False
        
    def add_warning(self, message: str):
        """Add a warning message."""
        self.warnings.append(message)
