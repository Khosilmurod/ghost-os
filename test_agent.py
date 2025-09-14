#!/usr/bin/env python3
"""
Quick test script for the Advanced AskUI Agent
"""

import asyncio
from advanced_askui_agent import AdvancedVisionAgent

async def test_basic_functions():
    """Test basic agent functions"""
    print("🧪 Testing Advanced AskUI Agent")
    print("=" * 30)
    
    agent = AdvancedVisionAgent()
    
    # Test screenshot
    print("📸 Testing screenshot...")
    screenshot = agent.take_screenshot("test")
    print(f"Screenshot saved: {screenshot}")
    
    # Test a simple command
    print("\n🤖 Testing simple command...")
    success = await agent.act("open chrome")
    print(f"Chrome open result: {'✅' if success else '❌'}")
    
    print("\n✨ Basic test completed!")

if __name__ == "__main__":
    asyncio.run(test_basic_functions())
