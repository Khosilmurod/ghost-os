"""AI planner that converts natural language to action plans."""

import json
import os
import re
import logging
from typing import Tuple, Optional, Union, Any
from .plan_schema import Plan, Action, PlanMetadata
from .prompt import build_messages, FALLBACK_TEMPLATES, get_app_name_from_text, SYSTEM_PROMPT

logger = logging.getLogger(__name__)

# Try to import LLM clients
try:
    import openai
    from openai import OpenAI
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False
    OpenAI = Any  # type alias for missing class
    
try:
    import anthropic
    from anthropic import Anthropic
    HAS_ANTHROPIC = True
except ImportError:
    HAS_ANTHROPIC = False
    Anthropic = Any  # type alias for missing class


class Planner:
    """AI planner for converting natural language to action plans."""
    
    def __init__(self, model: str = "gpt-4-mini", api_key: Optional[str] = None):
        """Initialize the planner with model configuration."""
        self.model = model
        self.api_key = api_key or self._get_api_key()
        self.openai_client = None
        self.anthropic_client = None
        
        # Initialize the appropriate client based on model
        if "gpt" in model.lower() or "openai" in model.lower():
            if not HAS_OPENAI:
                raise ImportError("OpenAI library not installed. Run: pip install openai")
            if not self.api_key:
                raise ValueError("OpenAI API key required. Set OPENAI_API_KEY environment variable.")
            self.openai_client = OpenAI(api_key=self.api_key)
            self.provider = "openai"
        elif "claude" in model.lower() or "anthropic" in model.lower():
            if not HAS_ANTHROPIC:
                raise ImportError("Anthropic library not installed. Run: pip install anthropic")
            if not self.api_key:
                raise ValueError("Anthropic API key required. Set ANTHROPIC_API_KEY environment variable.")
            self.anthropic_client = Anthropic(api_key=self.api_key)
            self.provider = "anthropic"
        else:
            raise ValueError(f"Unsupported model: {model}")
        
        logger.info(f"Initialized planner with {self.provider} model: {model}")
    
    def _get_api_key(self) -> Optional[str]:
        """Get API key from environment variables."""
        if "gpt" in self.model.lower() or "openai" in self.model.lower():
            return os.getenv("OPENAI_API_KEY")
        elif "claude" in self.model.lower() or "anthropic" in self.model.lower():
            # Try both ANTHROPIC_API_KEY and CLAUDE_API_KEY environment variables
            return os.getenv("ANTHROPIC_API_KEY") or os.getenv("CLAUDE_API_KEY")
        return None
    
    def make_plan(self, command: str) -> Tuple[bool, Optional[Plan], str]:
        """
        Create an action plan from a natural language command.
        
        Args:
            command: Natural language command from user
            
        Returns:
            Tuple of (success, plan, error_message)
        """
        try:
            # First try LLM
            success, plan, error = self._try_llm_plan(command)
            if success and plan:
                logger.info(f"Generated plan via LLM: {len(plan.steps)} steps")
                return True, plan, ""
            
            logger.warning(f"LLM plan failed: {error}")
            
            # Fall back to templates
            success, plan, error = self._try_template_plan(command)
            if success and plan:
                logger.info(f"Generated plan via template: {len(plan.steps)} steps")
                return True, plan, ""
            
            logger.error(f"All planning methods failed")
            return False, None, f"Could not generate plan: LLM failed ({error}), no templates matched"
            
        except Exception as e:
            logger.error(f"Error in make_plan: {e}")
            return False, None, f"Planning error: {str(e)}"
    
    def _try_llm_plan(self, command: str) -> Tuple[bool, Optional[Plan], str]:
        """Try to generate plan using LLM."""
        try:
            messages = build_messages(command, provider=self.provider)
            content = ""
            
            if self.provider == "openai" and self.openai_client:
                # Using OpenAI's latest API
                logger.info(f"Using OpenAI model: {self.model}")
                try:
                    response = self.openai_client.chat.completions.create(
                        model=self.model,
                        messages=messages,
                        temperature=0.2,
                        max_tokens=1000
                    )
                    content = response.choices[0].message.content
                except Exception as e:
                    logger.error(f"OpenAI API error: {e}")
                    raise
                
            elif self.provider == "anthropic" and self.anthropic_client:
                # Using Anthropic's latest API
                logger.info(f"Using Anthropic model: {self.model}")
                try:
                    # Extract the user message
                    user_message = messages[0]["content"]
                    
                    # Create a message with the latest Anthropic SDK (v0.67.0)
                    # which has a messages.create() method
                    response = self.anthropic_client.messages.create(
                        model=self.model,
                        max_tokens=1000,
                        temperature=0.2,
                        system=SYSTEM_PROMPT,
                        messages=[
                            {"role": "user", "content": user_message}
                        ]
                    )
                    
                    # Process the response content (which is a list of content blocks in v0.67.0)
                    if hasattr(response, 'content'):
                        text_blocks = []
                        for block in response.content:
                            if hasattr(block, 'text'):
                                text_blocks.append(block.text)
                        content = "".join(text_blocks)
                        logger.info(f"Received content from Anthropic (length: {len(content)})")
                except Exception as e:
                    logger.error(f"Anthropic API error: {str(e)}")
                    raise
            
            else:
                return False, None, "Unknown provider or client not initialized"
            
            if not content or len(content.strip()) == 0:
                return False, None, "Empty response from LLM"
            
            if not content:
                return False, None, "Empty response from LLM"
            
            # Parse JSON response
            plan_data = json.loads(content.strip())
            
            # Validate and create Plan object
            plan = Plan(**plan_data)
            
            return True, plan, ""
            
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse LLM JSON: {e}")
            return False, None, f"Invalid JSON from LLM: {str(e)}"
        except Exception as e:
            logger.warning(f"LLM request failed: {e}")
            return False, None, f"LLM error: {str(e)}"
    
    def _try_template_plan(self, command: str) -> Tuple[bool, Optional[Plan], str]:
        """Try to generate plan using fallback templates."""
        command_lower = command.lower().strip()
        
        for template_name, template_config in FALLBACK_TEMPLATES.items():
            pattern = template_config["pattern"]
            template = template_config["template"]
            
            match = re.search(pattern, command_lower)
            if match:
                try:
                    # Extract variables from regex groups
                    variables = {}
                    if template_name == "open_app":
                        app_text = match.group(1)
                        variables["app_name"] = get_app_name_from_text(app_text)
                    elif template_name == "open_app_and_url":
                        app_text = match.group(1)
                        variables["app_name"] = get_app_name_from_text(app_text)
                        variables["url"] = match.group(2)
                    elif template_name == "open_url":
                        variables["url"] = match.group(1)
                    elif template_name == "rename_newest_pdf":
                        filename = match.group(1)
                        if not filename.endswith('.pdf'):
                            filename += '.pdf'
                        variables["filename"] = filename
                    elif template_name in ["click_on_text", "find_text"]:
                        variables["text"] = match.group(1)
                    elif template_name in ["click_at_coordinates", "move_mouse_to"]:
                        variables["x"] = int(match.group(1))
                        variables["y"] = int(match.group(2))
                    
                    # Replace variables in template
                    plan_data = self._substitute_template_variables(template, variables)
                    
                    # Create Plan object
                    plan = Plan(**plan_data)
                    
                    logger.info(f"Matched template: {template_name}")
                    return True, plan, ""
                    
                except Exception as e:
                    logger.warning(f"Template {template_name} failed: {e}")
                    continue
        
        return False, None, "No templates matched"
    
    def _substitute_template_variables(self, template: dict, variables: dict) -> dict:
        """Substitute variables in a template."""
        # Convert template to JSON string, substitute variables, parse back
        template_str = json.dumps(template)
        
        for key, value in variables.items():
            template_str = template_str.replace(f"{{{key}}}", str(value))
        
        return json.loads(template_str)


def create_planner(config: dict) -> Planner:
    """
    Create a planner from configuration.
    
    Args:
        config: Configuration dictionary
        
    Returns:
        Initialized planner
    """
    model = config.get("model", "gpt-4-mini")
    api_key = None  # Let Planner get from env vars
    
    # Check if explicit provider is set in config
    provider = config.get("provider")
    if provider == "anthropic" and "claude" not in model.lower():
        # Force use of Claude model if anthropic provider is specified
        model = "claude-3-haiku"
    elif provider == "openai" and "gpt" not in model.lower():
        # Force use of GPT model if openai provider is specified
        model = "gpt-4-mini"
    
    # Also check environment variable
    env_provider = os.getenv("AGENT_PROVIDER")
    if env_provider == "anthropic" and "claude" not in model.lower():
        model = "claude-3-haiku"
    elif env_provider == "openai" and "gpt" not in model.lower():
        model = "gpt-4-mini"
    
    return Planner(model=model, api_key=api_key)


def quick_plan(command: str, model: str = "gpt-4-mini") -> Tuple[bool, Optional[Plan], str]:
    """
    Quick function to generate a plan without creating a persistent planner.
    
    Args:
        command: Natural language command
        model: Model to use
        
    Returns:
        Tuple of (success, plan, error_message)
    """
    try:
        planner = Planner(model=model)
        return planner.make_plan(command)
    except Exception as e:
        return False, None, str(e)
