# AI OS Agent - Visual Feedback System

## 🎯 Overview

This AI OS Agent now includes a **complete visual feedback loop system** that enables the agent to:
- **See** the screen in real-time
- **Execute** actions based on visual input
- **Observe** changes and outcomes  
- **Adapt** and replan dynamically

This creates a "Comet browser"-like experience where the agent can autonomously complete multi-step tasks through visual observation and interaction.

## ✨ Key Features

### 🔍 Visual Capabilities
- **Screen Capture**: Real-time screenshot capture
- **OCR Text Recognition**: Extract and analyze text from screen using Tesseract
- **Image Matching**: Find UI elements and buttons visually
- **Change Detection**: Monitor screen changes between actions
- **Visual Navigation**: Click on text, images, and UI elements

### 🔄 Feedback Loop System
- **State Machine**: PLANNING → EXECUTING → OBSERVING → REPLANNING
- **Background Monitoring**: Continuous screen observation
- **Dynamic Adaptation**: Replan based on visual feedback
- **Context Awareness**: Understand task progress through visual cues
- **Multi-step Execution**: Handle complex tasks with multiple stages

### 🤖 AI Integration
- **Claude 3 Haiku**: Fast, efficient planning with Anthropic API
- **Visual Prompting**: Context-aware prompts based on screen state
- **Intelligent Replanning**: Smart adaptation when tasks don't go as expected
- **Error Recovery**: Detect and recover from visual interaction failures

## 🚀 Quick Start

### 1. Basic Visual Task
```bash
export ALLOW_AGENT=1
python -m ai-os-agent.agent.main feedback "Take a screenshot and analyze what's on screen" --apply
```

### 2. Complex Multi-step Task
```bash
export ALLOW_AGENT=1  
python -m ai-os-agent.agent.main feedback "Open Calculator and compute 25 * 4" --apply --max-iterations 10
```

### 3. Interactive Navigation
```bash
export ALLOW_AGENT=1
python -m ai-os-agent.agent.main feedback "Go to Google Calendar and create an event for tomorrow at 2pm" --apply --max-iterations 20
```

## 🛠 Architecture

### Core Components

1. **VisualFeedbackAgent** (`feedback_loop.py`)
   - Main orchestrator for feedback loops
   - Manages state transitions and iteration control
   - Handles replanning and adaptation logic

2. **Visual System** (`visual.py`)
   - Screen capture and analysis
   - OCR text extraction with Tesseract
   - Visual element detection and interaction
   - Change detection between screenshots

3. **Enhanced Executor** (`executor.py`)
   - Extended with 8 new visual action types
   - Supports screenshot, text finding, image matching
   - Mouse control and visual interaction

4. **Plan Schema** (`plan_schema.py`)
   - New visual action types: `take_screenshot`, `find_text`, `click_text`, etc.
   - Enhanced planning capabilities for visual tasks

### Visual Action Types

- `take_screenshot`: Capture screen
- `find_text`: Locate text using OCR
- `click_text`: Click on specific text 
- `find_image`: Template matching for images
- `click_image`: Click on image elements
- `move_mouse`: Precise mouse positioning
- `click_at`: Click at coordinates
- `wait_for_text`: Wait for text to appear

## 🎬 Demo Scripts

### Run Complete Demo
```bash
./demo_final.sh
```

### Run Complex Task Demo  
```bash
./demo_complex.sh
```

## 🔧 Technical Details

### Dependencies
- **Python 3.13** with virtual environment
- **Anthropic SDK 0.67.0** for Claude API
- **PyAutoGUI** for screen control
- **OpenCV** for image processing  
- **Tesseract OCR** for text recognition
- **PIL/Pillow** for image handling

### Installation Requirements
```bash
# Install Tesseract OCR (required for text recognition)
brew install tesseract

# Python dependencies are already installed in venv
```

### Configuration
- Uses `claude-3-haiku-20240307` model for fast responses
- Configurable max iterations (default: 20)
- Built-in safety guards and permission checks
- Background monitoring with 500ms intervals

## 🌟 Use Cases

### Simple Tasks
- Take screenshots and analyze content
- Find and click on specific text or buttons
- Wait for applications to load
- Basic UI navigation

### Complex Multi-step Tasks
- **Calendar Management**: "Go to Google Calendar and create an event for tomorrow at 2pm called Meeting"
- **Email Composition**: "Open Gmail and compose an email to john@example.com with subject 'Project Update'"
- **File Management**: "Find the document called 'report.pdf' and move it to the Desktop"
- **System Configuration**: "Open System Preferences and change the wallpaper"

### Interactive Workflows  
- **E-commerce**: "Go to Amazon and add iPhone 15 to cart"
- **Research**: "Search for 'AI agents' on Google and open the first 3 results"
- **Social Media**: "Post a status update on Twitter about the new project"
- **Development**: "Open VS Code and create a new Python file called 'test.py'"

## 🚦 Commands

### Feedback Command
```bash
python -m ai-os-agent.agent.main feedback [OPTIONS] COMMAND

Options:
  --apply                    Execute actions (requires ALLOW_AGENT=1)
  --model TEXT              Override default model  
  --max-iterations INTEGER  Maximum feedback iterations [default: 20]
```

### Examples
```bash
# Dry run (plan only)
python -m ai-os-agent.agent.main feedback "Open Calculator"

# Execute with feedback (requires permission)  
ALLOW_AGENT=1 python -m ai-os-agent.agent.main feedback "Open Calculator" --apply

# Custom iteration limit
ALLOW_AGENT=1 python -m ai-os-agent.agent.main feedback "Complex task" --apply --max-iterations 30
```

## 🎯 Next Steps

The visual feedback system is now complete and ready for:

1. **Real-world Testing**: Try complex multi-step tasks
2. **Performance Optimization**: Fine-tune OCR and visual detection
3. **Extended Capabilities**: Add more visual actions and interactions
4. **Integration**: Connect with other automation tools and APIs
5. **User Interface**: Build a GUI for easier task management

## 🏆 Achievement Unlocked

✅ **Complete Visual Feedback Loop System**
- Screen monitoring and analysis ✅
- OCR text recognition with Tesseract ✅  
- Dynamic replanning and adaptation ✅
- Multi-step task execution ✅
- Real-time visual interaction ✅
- "Comet browser"-like autonomous navigation ✅

Your AI OS Agent can now see, think, act, and adapt - just like you requested! 🎉
