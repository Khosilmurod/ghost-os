#!/usr/bin/env python3
"""
Setup script for Hybrid AI Web Agent
"""

import subprocess
import sys
import os

def install_packages():
    """Install required Python packages"""
    packages = [
        'anthropic',
        'pillow',
    ]
    
    for package in packages:
        print(f"Installing {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])

def check_api_key():
    """Check if Anthropic API key is set"""
    api_key = os.getenv('ANTHROPIC_API_KEY')
    if not api_key:
        print("\n❌ ANTHROPIC_API_KEY not found!")
        print("Please set it with:")
        print("export ANTHROPIC_API_KEY='your-api-key-here'")
        return False
    else:
        print(f"✅ API key found: {api_key[:20]}...")
        return True

def test_screenshot():
    """Test screenshot functionality"""
    try:
        result = subprocess.run(['screencapture', '--help'], capture_output=True)
        if result.returncode == 0:
            print("✅ screencapture available")
            return True
        else:
            print("❌ screencapture not available")
            return False
    except:
        print("❌ screencapture command failed")
        return False

def main():
    print("🛠️  Setting up Hybrid AI Web Agent...\n")
    
    # Install packages
    try:
        install_packages()
        print("✅ All packages installed")
    except Exception as e:
        print(f"❌ Package installation failed: {e}")
        return
    
    # Check API key
    if not check_api_key():
        return
    
    # Test screenshot
    if not test_screenshot():
        print("❌ Screenshot functionality not available")
        return
    
    print("\n🎉 Setup complete! Ready to run hybrid_ai_agent.py")
    print("\n🚀 Run with:")
    print("python3 hybrid_ai_agent.py")

if __name__ == "__main__":
    main()
