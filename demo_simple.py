#!/usr/bin/env python3
"""
Simple AI Agent Demo - AskUI Style Interface
"""

import asyncio
import sys
import os

# Add the project to Python path  
sys.path.insert(0, os.path.dirname(__file__))

# Import the VisionAgent 
from ai_os_agent.agent.simple_agent import VisionAgent

async def basic_demo():
    """Basic demo showing natural language UI actions"""
    print("🎬 Simple AI Agent Demo - Basic Actions")
    print("=" * 50)
    
    agent = VisionAgent()
    
    # Basic screenshot
    print("\n📸 Taking screenshot...")
    success = await agent.act("take a screenshot")
    print(f"Result: {'✅ Success' if success else '❌ Failed'}")
    
    # Open Calculator
    print("\n🧮 Opening Calculator...")
    await agent.act("open spotlight search")
    await asyncio.sleep(1)
    await agent.act("type 'calculator'")
    await agent.act("press enter")
    await asyncio.sleep(2)
    
    # Close Calculator  
    print("\n🔚 Closing Calculator...")
    await agent.act("press cmd+q")
    
    print("\n✅ Basic demo completed!")

async def advanced_demo():
    """Advanced demo with complex actions"""
    print("\n🎬 Simple AI Agent Demo - Advanced Actions")
    print("=" * 50)
    
    agent = VisionAgent()
    
    # Safari demo
    print("\n🌐 Opening Safari and navigating...")
    await agent.act("open spotlight search")
    await asyncio.sleep(1)
    await agent.act("type 'safari'")
    await agent.act("press enter")
    await asyncio.sleep(3)
    
    # Navigate to a website
    await agent.act("press cmd+l")  # Focus address bar
    await asyncio.sleep(1)
    await agent.act("type 'google.com'")
    await agent.act("press enter")
    await asyncio.sleep(3)
    
    # Scroll down
    await agent.act("scroll down")
    await asyncio.sleep(1)
    
    # Close Safari
    await agent.act("press cmd+q")
    
    print("\n✅ Advanced demo completed!")

async def main():
    """Run all demos"""
    print("🚀 Simple AI Agent - Natural Language UI Automation")
    print("Powered by your existing visual feedback system")
    print("=" * 60)
    
    try:
        await basic_demo()
        
        input("\nPress Enter to continue to advanced demo...")
        await advanced_demo()
        
        print("\n🎉 All demos completed successfully!")
        print("\n💡 Usage in your code:")
        print("```python")
        print("from ai_os_agent.agent.simple_agent import VisionAgent")
        print("")
        print("agent = VisionAgent()")
        print("await agent.act('open spotlight, type safari, press enter')")
        print("await agent.act('click the address bar, type google.com, press enter')")
        print("await agent.act('wait for page to load, scroll down')")
        print("```")
        
    except KeyboardInterrupt:
        print("\n⏹  Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
