"""
Simplified AI OS Agent using natural language actions
Inspired by AskUI's VisionAgent interface
"""

import asyncio
import logging
from typing import Optional
from .exec.askui_visual import simple_agent

logger = logging.getLogger(__name__)

class SimpleAIAgent:
    """
    Simplified AI agent with natural language interface
    Similar to AskUI's VisionAgent but using existing infrastructure
    """
    
    def __init__(self):
        self.agent = simple_agent
        logger.info("SimpleAIAgent initialized")
    
    async def act(self, command: str) -> bool:
        """
        Execute a natural language UI command
        
        Args:
            command: Natural language description of action
            
        Returns:
            True if successful, False otherwise
        """
        logger.info(f"Executing: {command}")
        result = await self.agent.act(command)
        
        if result:
            logger.info(f"✅ Success: {command}")
        else:
            logger.warning(f"❌ Failed: {command}")
        
        return result
    
    def act_sync(self, command: str) -> bool:
        """Synchronous version of act()"""
        return asyncio.run(self.act(command))

# For compatibility with AskUI-style usage
VisionAgent = SimpleAIAgent
