#!/usr/bin/env python3
"""
Setup script for AI OS Agent with AskUI interface
"""

import os
import sys
import subprocess
import importlib.util
from typing import List, Tuple

def run_command(command: str, description: str) -> bool:
    """Run a shell command with description"""
    print(f"🔧 {description}...")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} completed")
            return True
        else:
            print(f"❌ {description} failed:")
            print(result.stderr)
            return False
    except Exception as e:
        print(f"❌ {description} error: {e}")
        return False

def check_python_version() -> bool:
    """Check Python version compatibility"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} is not supported. Need Python 3.8+")
        return False

def check_macos() -> bool:
    """Check if running on macOS"""
    if os.uname().sysname == "Darwin":
        print("✅ Running on macOS")
        return True
    else:
        print("❌ This agent requires macOS")
        return False

def install_package(package: str) -> bool:
    """Install a Python package using pip"""
    return run_command(f"pip install {package}", f"Installing {package}")

def check_package(package: str) -> bool:
    """Check if a package is installed"""
    spec = importlib.util.find_spec(package)
    return spec is not None

def install_dependencies() -> bool:
    """Install required Python dependencies"""
    dependencies = [
        "pillow",           # PIL for image processing
        "pytesseract",      # OCR functionality  
        "opencv-python",    # Computer vision (optional)
        "numpy",            # Numerical operations
        "asyncio-mqtt",     # Async operations (if needed)
    ]
    
    print("📦 Installing Python dependencies...")
    all_success = True
    
    for dep in dependencies:
        if not check_package(dep.replace("-", "_")):  # Handle package name differences
            if not install_package(dep):
                all_success = False
        else:
            print(f"✅ {dep} already installed")
    
    return all_success

def install_tesseract() -> bool:
    """Install Tesseract OCR using Homebrew"""
    # Check if tesseract is already installed
    if subprocess.run("which tesseract", shell=True, capture_output=True).returncode == 0:
        print("✅ Tesseract already installed")
        return True
    
    # Check if Homebrew is installed
    if subprocess.run("which brew", shell=True, capture_output=True).returncode != 0:
        print("❌ Homebrew not found. Please install Homebrew first:")
        print("   /bin/bash -c \"$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\"")
        return False
    
    # Install tesseract
    return run_command("brew install tesseract", "Installing Tesseract OCR")

def setup_directories() -> bool:
    """Create necessary directories"""
    directories = [
        "/tmp/ai_os_screenshots",
        os.path.expanduser("~/ai_os_agent_logs")
    ]
    
    print("📁 Setting up directories...")
    for directory in directories:
        try:
            os.makedirs(directory, exist_ok=True)
            print(f"✅ Created directory: {directory}")
        except Exception as e:
            print(f"❌ Failed to create {directory}: {e}")
            return False
    
    return True

def set_permissions() -> bool:
    """Set necessary permissions for macOS automation"""
    print("🔐 Setting up macOS permissions...")
    print("⚠️  You may need to grant the following permissions manually:")
    print("   1. System Preferences → Security & Privacy → Privacy → Accessibility")
    print("   2. Add Terminal (or your Python IDE) to allowed apps")
    print("   3. System Preferences → Security & Privacy → Privacy → Screen Recording") 
    print("   4. Add Terminal (or your Python IDE) to allowed apps")
    print("   5. Restart your terminal/IDE after granting permissions")
    
    return True

def verify_installation() -> Tuple[bool, List[str]]:
    """Verify the installation"""
    print("🔍 Verifying installation...")
    
    issues = []
    
    # Check Python packages
    required_packages = ["PIL", "pytesseract", "cv2", "numpy"]
    for package in required_packages:
        if not check_package(package):
            issues.append(f"Python package '{package}' not found")
    
    # Check system commands
    system_commands = ["screencapture", "osascript", "tesseract"]
    for cmd in system_commands:
        if subprocess.run(f"which {cmd}", shell=True, capture_output=True).returncode != 0:
            issues.append(f"System command '{cmd}' not found")
    
    # Check directories
    directories = ["/tmp/ai_os_screenshots"]
    for directory in directories:
        if not os.path.exists(directory):
            issues.append(f"Directory '{directory}' not found")
    
    success = len(issues) == 0
    return success, issues

def create_example_usage() -> bool:
    """Create example usage file"""
    example_content = '''#!/usr/bin/env python3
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
'''
    
    try:
        with open("example_usage.py", "w") as f:
            f.write(example_content)
        print("✅ Created example_usage.py")
        return True
    except Exception as e:
        print(f"❌ Failed to create example_usage.py: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 AI OS Agent Setup")
    print("AskUI-style Interface for macOS")
    print("=" * 40)
    
    # Pre-flight checks
    if not check_python_version():
        return False
    
    if not check_macos():
        return False
    
    # Setup steps
    steps = [
        ("Installing Python dependencies", install_dependencies),
        ("Installing Tesseract OCR", install_tesseract), 
        ("Setting up directories", setup_directories),
        ("Setting permissions", set_permissions),
        ("Creating example usage", create_example_usage)
    ]
    
    failed_steps = []
    for step_name, step_func in steps:
        if not step_func():
            failed_steps.append(step_name)
    
    # Verify installation
    success, issues = verify_installation()
    
    print("\n" + "=" * 40)
    if success and not failed_steps:
        print("🎉 Setup completed successfully!")
        print("\nNext steps:")
        print("1. Grant accessibility permissions (see above)")
        print("2. Test with: python ai_os_agent_askui.py")
        print("3. Or try: python example_usage.py")
        
    else:
        print("⚠️  Setup completed with issues:")
        if failed_steps:
            print("Failed steps:")
            for step in failed_steps:
                print(f"  - {step}")
        if issues:
            print("Verification issues:")
            for issue in issues:
                print(f"  - {issue}")
        
        print("\nYou may need to resolve these issues manually.")
    
    print("\n📚 Documentation:")
    print("  - Main agent: ai_os_agent_askui.py")
    print("  - Vision agent: askui_vision_agent.py") 
    print("  - Configuration: config.py")
    print("  - Examples: example_usage.py")

if __name__ == "__main__":
    main()
