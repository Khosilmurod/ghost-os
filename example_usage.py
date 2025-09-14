#!/usr/bin/env python3
"""
Example usage of AI OS Agent with AskUI interface
"""

import asyncio
from ai_os_agent_askui import AITOSAgent

async def basic_example():
    """Basic usage example"""
    agent = AITOSAgent()
    
    # High-level task
    result = await agent.execute_task("Open calculator")
    print(f"Task result: {result.success}")
    
    # Direct AskUI-style command
    await agent.act("wait 2, press cmd+q")

async def advanced_example():
    """Advanced usage example"""
    agent = AITOSAgent()
    
    # Complex task with parameters
    result = await agent.execute_task(
        "Search Google for python tutorials", 
        query="python programming for beginners"
    )
    
    # Get execution summary
    summary = agent.get_execution_summary()
    print(f"Executed {summary['total_tasks']} tasks")
    print(f"Success rate: {summary['success_rate']:.1%}")

if __name__ == "__main__":
    print("Choose example to run:")
    print("1. Basic example")
    print("2. Advanced example")
    
    choice = input("Enter choice (1 or 2): ").strip()
    
    if choice == "1":
        asyncio.run(basic_example())
    elif choice == "2":
        asyncio.run(advanced_example())
    else:
        print("Invalid choice")
