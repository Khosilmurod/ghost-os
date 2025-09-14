# AI OS Agent with AskUI Interface

A natural language AI agent for macOS automation that provides AskUI-style interface for controlling applications and performing tasks through simple English commands.

## 🚀 Features

- **Natural Language Interface**: Control your Mac using simple English commands
- **AskUI-Style API**: Familiar `await agent.act("open safari, type google.com, press enter")` syntax
- **High-Level Task Execution**: Execute complex multi-step tasks with single commands
- **Screenshot Verification**: Automatic screenshot capture and OCR analysis for debugging
- **AppleScript Integration**: Reliable macOS system automation using native AppleScript
- **App Management**: Smart application launching, switching, and control
- **Task Planning**: Automatic decomposition of high-level tasks into executable steps

## 📋 Requirements

- **macOS**: This agent is designed specifically for macOS
- **Python 3.8+**: Modern Python with async/await support
- **Accessibility Permissions**: Required for system automation
- **Screen Recording Permissions**: Needed for screenshot analysis

## 🛠 Installation

### Quick Setup

```bash
# Clone or download the project
cd ghost_os

# Run the setup script
python setup.py
```

The setup script will:
- Install required Python packages
- Install Tesseract OCR via Homebrew
- Create necessary directories
- Guide you through permission setup
- Create example usage files

### Manual Installation

If the setup script fails, install manually:

```bash
# Install Python dependencies
pip install pillow pytesseract opencv-python numpy

# Install Tesseract OCR (requires Homebrew)
brew install tesseract

# Create directories
mkdir -p /tmp/ai_os_screenshots
mkdir -p ~/ai_os_agent_logs
```

### macOS Permissions

**Critical**: Grant these permissions for the agent to work:

1. **System Preferences → Security & Privacy → Privacy → Accessibility**
   - Add Terminal (or your Python IDE)
   - Enable access

2. **System Preferences → Security & Privacy → Privacy → Screen Recording**
   - Add Terminal (or your Python IDE) 
   - Enable access

3. **Restart** your terminal/IDE after granting permissions

## 🎯 Usage

### Basic AskUI-Style Commands

```python
import asyncio
from ai_os_agent_askui import AITOSAgent

async def basic_usage():
    agent = AITOSAgent()
    
    # Simple app control
    await agent.act("open calculator")
    await agent.act("wait 2")
    await agent.act("press cmd+q")
    
    # Multi-step commands
    await agent.act("open safari, wait 3, press cmd+l, type google.com, press enter")
    
    # Take screenshots for debugging
    await agent.act("take screenshot")

asyncio.run(basic_usage())
```

### High-Level Task Execution

```python
async def task_execution():
    agent = AITOSAgent()
    
    # Execute high-level tasks
    result = await agent.execute_task("Open calculator")
    print(f"Success: {result.success}")
    
    # Tasks with parameters
    result = await agent.execute_task(
        "Search Google for python tutorials",
        query="python programming for beginners"
    )
    
    # Get execution summary
    summary = agent.get_execution_summary()
    print(f"Success rate: {summary['success_rate']:.1%}")

asyncio.run(task_execution())
```

### Complex Workflows

```python
async def workflow_example():
    agent = AITOSAgent()
    
    # Execute multiple related tasks
    tasks = [
        "Open calculator",
        "Search Google for AI automation", 
        "Open calendar and create event"
    ]
    
    for task in tasks:
        result = await agent.execute_task(task)
        print(f"{task}: {'✅' if result.success else '❌'}")

asyncio.run(workflow_example())
```

## 📁 File Structure

```
ghost_os/
├── ai_os_agent_askui.py      # Main AI OS Agent
├── askui_vision_agent.py     # Core vision and automation engine
├── config.py                 # Configuration settings
├── setup.py                  # Installation script
├── example_usage.py          # Usage examples (created by setup)
├── README_ASKUI.md           # This documentation
└── /tmp/ai_os_screenshots/   # Screenshot storage
```

## 🔧 Configuration

Edit `config.py` to customize:

```python
# Automation settings
"action_delay": 0.3,          # Delay between actions
"app_launch_timeout": 10,     # App launch timeout
"screenshot_analysis": True,   # Enable screenshot verification

# OCR settings  
"ocr_confidence": 60,         # OCR confidence threshold
"debug_mode": True,           # Enable debug output
```

## 🎮 Available Commands

### App Control
- `"open calculator"` - Launch Calculator app
- `"open safari"` - Launch Safari browser
- `"open chrome"` - Launch Google Chrome
- `"press cmd+q"` - Quit current app

### Text Input
- `"type 'hello world'"` - Type text
- `"press enter"` - Press Enter key
- `"press cmd+c"` - Copy (Cmd+C)
- `"press cmd+v"` - Paste (Cmd+V)

### Navigation
- `"press tab"` - Move to next field
- `"press shift+tab"` - Move to previous field
- `"press cmd+l"` - Address bar (Safari/Chrome)

### System Control
- `"take screenshot"` - Capture screen
- `"wait 3"` - Wait 3 seconds
- `"press cmd+space"` - Open Spotlight

### Multi-Step Commands
```python
# Comma-separated commands execute in sequence
await agent.act("open safari, wait 2, press cmd+l, type google.com, press enter")
```

## 🧪 Testing

Run the included demos:

```bash
# Main agent with interactive demos
python ai_os_agent_askui.py

# Example usage patterns
python example_usage.py

# Test vision agent directly
python askui_vision_agent.py
```

## 🐛 Troubleshooting

### Common Issues

**Apps not launching:**
- Verify accessibility permissions are granted
- Check app names in `config.py` APP_CONFIGS
- Try `"open spotlight, type calculator, press enter"` instead

**Screenshots not working:**
- Grant screen recording permissions
- Check `/tmp/ai_os_screenshots/` directory exists
- Verify `screencapture` command works: `screencapture -x test.png`

**OCR not working:**
- Install Tesseract: `brew install tesseract`
- Check installation: `tesseract --version`
- Verify PIL/pytesseract: `python -c "import pytesseract; print('OK')"`

**Permission denied errors:**
- Restart terminal/IDE after granting permissions
- Add Python executable to accessibility permissions
- Try running with `sudo` (not recommended for regular use)

### Debug Mode

Enable debug mode in `config.py`:

```python
OS_AGENT_CONFIG["debug_mode"] = True
OS_AGENT_CONFIG["verbose_output"] = True
```

This will:
- Save screenshots at each step
- Show detailed AppleScript commands
- Log OCR analysis results
- Display execution timing

### Logs

Check logs for detailed error information:
- `/tmp/ai_os_agent.log` - Main log file
- Console output with timestamps
- Screenshot files in `/tmp/ai_os_screenshots/`

## 🎯 Advanced Usage

### Custom Task Templates

Add custom task templates in the TaskPlanner:

```python
self.task_templates["my_workflow"] = [
    "open safari",
    "wait 3",
    "press cmd+l",
    "type '{url}'",
    "press enter"
]
```

### Screenshot Analysis

Use built-in OCR for custom verification:

```python
# In your custom code
screenshot_path = await agent.vision_agent.take_screenshot()
text = agent.vision_agent.analyze_screenshot(screenshot_path)
if "expected text" in text.lower():
    print("Verification successful")
```

### Error Handling

```python
try:
    result = await agent.execute_task("complex task")
    if not result.success:
        print(f"Task failed: {result.error_message}")
        print(f"Completed {result.steps_completed}/{result.total_steps} steps")
except Exception as e:
    print(f"Execution error: {e}")
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Test on macOS with various apps
4. Submit a pull request

## 📄 License

MIT License - feel free to use and modify for your projects.

## 🙏 Acknowledgments

- Inspired by AskUI's natural language interface
- Built for macOS automation using native AppleScript
- OCR powered by Tesseract
- Screenshot analysis with PIL/OpenCV

---

**Need help?** Check the troubleshooting section or create an issue with:
- Your macOS version
- Python version
- Error messages
- Screenshots of permission settings
