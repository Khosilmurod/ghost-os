#!/usr/bin/env python3
"""
Test AskUI VisionAgent functionality
"""

import asyncio
from askui import VisionAgent

async def main():
    print("🔍 Testing AskUI VisionAgent...")
    
    try:
        # Create VisionAgent
        agent = VisionAgent()
        print("✅ VisionAgent created successfully")
        
        # Test basic action
        print("📸 Taking a screenshot...")
        await agent.act("take a screenshot")
        print("✅ Screenshot action completed")
        
        # Test opening an app
        print("🚀 Opening Calculator...")
        await agent.act("open spotlight search, type 'calculator', press enter")
        print("✅ Calculator opened")
        
        # Wait a bit and close
        await asyncio.sleep(2)
        print("🔚 Closing Calculator...")
        await agent.act("press cmd+q to quit calculator")
        
        print("🎉 AskUI test completed successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Make sure you have proper permissions for screen control")

if __name__ == "__main__":
    asyncio.run(main())
