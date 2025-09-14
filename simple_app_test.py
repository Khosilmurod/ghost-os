#!/usr/bin/env python3
"""
Simple App Opening Test - No async, just direct testing
"""

import pyautogui
import time
from datetime import datetime

# Configure pyautogui
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.3

def screenshot(name):
    """Take screenshot with timestamp"""
    ts = datetime.now().strftime("%H%M%S")
    filename = f"/tmp/test_{ts}_{name}.png"
    pyautogui.screenshot().save(filename)
    print(f"📸 {filename}")
    return filename

def test_app_opening(app_name="calculator"):
    """Test opening an app step by step"""
    print(f"\n🧪 Testing: {app_name}")
    print("-" * 30)
    
    # Step 1: Initial state
    print("1️⃣ Taking initial screenshot...")
    screenshot("01_initial")
    
    # Step 2: Open Spotlight  
    print("2️⃣ Opening Spotlight (Cmd+Space)...")
    pyautogui.hotkey('cmd', 'space')
    time.sleep(1.5)
    screenshot("02_spotlight")
    
    # Step 3: Type app name
    print(f"3️⃣ Typing '{app_name}'...")
    pyautogui.typewrite(app_name, interval=0.15)
    time.sleep(1.0)
    screenshot("03_typed")
    
    # Step 4: Press Enter
    print("4️⃣ Pressing Enter...")
    pyautogui.press('enter')
    time.sleep(3.0)  # Wait for app launch
    screenshot("04_after_enter")
    
    # Step 5: Final state
    print("5️⃣ Final state...")
    time.sleep(1.0)
    screenshot("05_final")
    
    print(f"✅ Test completed for {app_name}")
    return True

def test_spotlight_search():
    """Test what Spotlight shows when we search"""
    print("\n🔍 Testing Spotlight Search Behavior")
    print("-" * 40)
    
    # Open Spotlight
    print("Opening Spotlight...")
    pyautogui.hotkey('cmd', 'space')
    time.sleep(1.0)
    screenshot("spotlight_empty")
    
    # Type 'calc'
    print("Typing 'calc'...")
    pyautogui.typewrite('calc')
    time.sleep(1.0)
    screenshot("spotlight_calc")
    
    # Clear and try 'calculator'
    print("Clearing and typing 'calculator'...")
    pyautogui.hotkey('cmd', 'a')  # Select all
    pyautogui.typewrite('calculator')
    time.sleep(1.0)
    screenshot("spotlight_calculator")
    
    # Try pressing down arrow
    print("Pressing down arrow...")
    pyautogui.press('down')
    time.sleep(0.5)
    screenshot("spotlight_down_arrow")
    
    # Press enter
    print("Pressing Enter...")
    pyautogui.press('enter')
    time.sleep(3.0)
    screenshot("spotlight_final")
    
    print("✅ Spotlight test completed")

def quick_test():
    """Quick test - just try to open calculator"""
    print("🚀 Quick Calculator Test")
    print("=" * 25)
    
    screenshot("before")
    
    print("Opening Spotlight...")
    pyautogui.hotkey('cmd', 'space')
    time.sleep(1)
    screenshot("spotlight_opened")
    
    print("Typing 'calculator'...")
    pyautogui.typewrite('calculator')
    time.sleep(1)
    screenshot("typed_calculator")
    
    print("Pressing Enter...")
    pyautogui.press('enter')
    time.sleep(3)
    screenshot("after_enter")
    
    print("Done! Check screenshots:")
    print("ls -la /tmp/test_*.png")

if __name__ == "__main__":
    print("🔧 Simple App Opening Test")
    print("Choose test:")
    print("1. Quick test")
    print("2. Full app test")
    print("3. Spotlight analysis")
    
    try:
        choice = input("Enter choice (1-3): ").strip()
        
        if choice == "1":
            quick_test()
        elif choice == "2":
            test_app_opening("calculator")
        elif choice == "3":
            test_spotlight_search()
        else:
            print("Running quick test...")
            quick_test()
            
    except KeyboardInterrupt:
        print("\n⏹ Test interrupted")
    except Exception as e:
        print(f"❌ Error: {e}")
        screenshot("error_state")
