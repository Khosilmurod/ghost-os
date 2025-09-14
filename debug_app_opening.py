#!/usr/bin/env python3
"""
Debug App Opening - Take screenshots to see what's actually happening
"""

import asyncio
import pyautogui
import time
import os
from datetime import datetime

# Configure pyautogui
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.5

def take_debug_screenshot(step_name):
    """Take a screenshot and save it with timestamp"""
    timestamp = datetime.now().strftime("%H%M%S")
    filename = f"/tmp/debug_{timestamp}_{step_name}.png"
    screenshot = pyautogui.screenshot()
    screenshot.save(filename)
    print(f"📸 Screenshot saved: {filename}")
    return filename

async def debug_app_opening(app_name="calculator"):
    """Debug the complete app opening process with screenshots"""
    print(f"🔍 Debugging app opening for: {app_name}")
    print("Taking screenshots at each step...")
    
    try:
        # Step 1: Take initial screenshot
        take_debug_screenshot("01_initial_state")
        
        # Step 2: Open Spotlight
        print("\n🔍 Opening Spotlight...")
        pyautogui.hotkey('cmd', 'space')
        await asyncio.sleep(1.0)  # Longer wait
        take_debug_screenshot("02_spotlight_opened")
        
        # Step 3: Type app name
        print(f"⌨️ Typing '{app_name}'...")
        pyautogui.typewrite(app_name, interval=0.1)  # Slower typing
        await asyncio.sleep(1.0)
        take_debug_screenshot("03_app_name_typed")
        
        # Step 4: Press Enter
        print("⏎ Pressing Enter...")
        pyautogui.press('enter')
        await asyncio.sleep(3.0)  # Wait for app to launch
        take_debug_screenshot("04_after_enter_pressed")
        
        # Step 5: Check if app opened
        print("🔍 Checking if app is visible...")
        await asyncio.sleep(2.0)
        take_debug_screenshot("05_final_state")
        
        print("\n✅ Debug sequence completed!")
        print("📁 Check screenshots in /tmp/ folder:")
        print("   ls -la /tmp/debug_*.png")
        
    except Exception as e:
        print(f"❌ Error during debugging: {e}")
        take_debug_screenshot("99_error_state")

async def test_multiple_apps():
    """Test opening multiple apps to see which ones work"""
    apps = ["calculator", "textedit", "finder", "safari"]
    
    for app in apps:
        print(f"\n{'='*50}")
        print(f"Testing app: {app}")
        print(f"{'='*50}")
        
        await debug_app_opening(app)
        
        # Wait and close any opened app
        await asyncio.sleep(2)
        print("🔚 Closing any open app...")
        pyautogui.hotkey('cmd', 'q')
        await asyncio.sleep(2)
        
        input(f"Press Enter to test next app ({app} -> next)...")

async def spotlight_analysis():
    """Analyze exactly what's in Spotlight when we type"""
    print("\n🔬 Analyzing Spotlight behavior...")
    
    # Open Spotlight
    print("Opening Spotlight...")
    pyautogui.hotkey('cmd', 'space')
    await asyncio.sleep(1.0)
    take_debug_screenshot("spotlight_empty")
    
    # Type partial app name
    print("Typing 'calc'...")
    pyautogui.typewrite('calc', interval=0.2)
    await asyncio.sleep(1.0)
    take_debug_screenshot("spotlight_calc_partial")
    
    # Complete the word
    print("Completing to 'calculator'...")
    pyautogui.typewrite('ulator', interval=0.2)
    await asyncio.sleep(1.0)
    take_debug_screenshot("spotlight_calculator_full")
    
    # Try pressing down arrow to select
    print("Pressing down arrow to select...")
    pyautogui.press('down')
    await asyncio.sleep(0.5)
    take_debug_screenshot("spotlight_after_down_arrow")
    
    # Press enter
    print("Pressing Enter...")
    pyautogui.press('enter')
    await asyncio.sleep(3.0)
    take_debug_screenshot("after_enter_final")
    
    # Close Spotlight if still open
    pyautogui.press('escape')

async def main():
    print("🚀 App Opening Debug Tool")
    print("This will take screenshots at each step to see what's happening")
    print("=" * 60)
    
    choice = input("Choose test:\n1. Debug single app (calculator)\n2. Test multiple apps\n3. Analyze Spotlight behavior\nEnter choice (1-3): ")
    
    if choice == "1":
        await debug_app_opening("calculator")
    elif choice == "2":
        await test_multiple_apps()
    elif choice == "3":
        await spotlight_analysis()
    else:
        print("Invalid choice, running single app debug...")
        await debug_app_opening("calculator")
    
    print("\n🎯 Next steps:")
    print("1. Look at the screenshots in /tmp/")
    print("2. Check which step is failing")
    print("3. See if Spotlight is finding the apps")
    print("4. Check if Enter is being pressed correctly")

if __name__ == "__main__":
    asyncio.run(main())
