# 🤖 AI OS Agent - HackMIT 2025 MVP

A weekend hackathon MVP that converts natural language commands into OS actions using AppleScript on macOS.

## 🚀 Quick Start

The agent is already set up and ready to use!

```bash
cd /Users/khosilmurod/Desktop/new_temp/ghost_os

# Set up the environment
python3 -m venv venv
source venv/bin/activate
pip install -r ai-os-agent/requirements.txt
pip install anthropic==0.67.0

# Check available commands
python -m ai-os-agent.agent.main --help

# Generate a plan
python -m ai-os-agent.agent.main plan "open chrome and go to hackmit.org"

# Execute a plan (dry run)
python -m ai-os-agent.agent.main run "open chrome and go to hackmit.org"

# Execute a plan (for real)
ALLOW_AGENT=1 python -m ai-os-agent.agent.main run "open chrome and go to hackmit.org" --apply

# Or run the demo script to see all features
./demo.sh
```

## ✅ What's Working

1. **Natural Language Planning**: Converts commands to structured action plans
   - Fallback templates for common commands (no API key needed!)
   - Full LLM support with OpenAI/Anthropic integration
   - Compound commands like "open chrome and go to github.com"

2. **Safe Execution**: 
   - Dry-run mode by default
   - Requires `ALLOW_AGENT=1` and `--apply` for real execution
   - Sandbox restrictions on allowed apps and paths

3. **OS Actions Implemented**:
   - ✅ `open_app` - Open applications like Chrome, Finder, Terminal
   - ✅ `open_url` - Navigate to websites
   - ✅ `wait` - Pause between actions
   - ✅ `key_press` - Send keyboard shortcuts
   - ✅ `type_text` - Type text
   - ✅ `copy_file` / `move_file` - File operations
   - ✅ `create_file` - Create new files

4. **State Management**:
   - Tracks last opened app and URL
   - Session counter
   - Undo operation history (ready for implementation)

5. **Security Features**:
   - App allowlist (Chrome, Safari, Finder, Terminal, VS Code, TextEdit)
   - Path restrictions (Desktop, Downloads, Documents, tmp, home)
   - All actions logged for undo capability

## 📁 Project Structure

```
ghost_os/
├── .venv/                    # Python virtual environment
└── ai-os-agent/
    ├── agent/
    │   ├── main.py          # CLI interface
    │   ├── planner/         # Natural language → Plan
    │   │   ├── planner.py   # LLM + template planning
    │   │   └── plan_schema.py # Action/Plan models
    │   ├── exec/            # Plan execution
    │   │   ├── executor.py  # Main executor
    │   │   ├── guards.py    # Security checks
    │   │   └── actions/     # OS action implementations
    │   ├── state/           # State management
    │   └── utils/           # Helpers
    ├── config/              # Configuration files
    │   ├── allowlists.yaml  # Security config
    │   └── settings.yaml    # App settings
    ├── data/                # Persistent data
    └── .env.example         # API key template
```

## 🔧 Configuration

To enable LLM-powered planning (enhanced with both OpenAI and Anthropic integration):

1. Copy `.env.example` to `.env`
2. Add your OpenAI or Anthropic API key:
   ```
   OPENAI_API_KEY=your_openai_key
   # OR
   ANTHROPIC_API_KEY=your_anthropic_key
   ```
3. Configure model settings in `ai-os-agent/config/settings.yaml`:
   ```yaml
   model: claude-3-haiku  # or gpt-4-mini
   provider: anthropic    # or openai
   ```
4. The agent will use the LLM for complex commands and fall back to templates when needed

## 🎯 Demo Commands

```bash
# Run the demo script
cd ai-os-agent
./demo.sh

# Example commands that work with templates:
"open chrome"
"open google chrome and go to github.com"
"go to hackmit.org"
"open finder"
"open terminal"
```

## 🚧 Limitations

- **Limited Templates**: Currently supports `open_app`, `open_url`, `open_app_and_url`, and `rename_newest_pdf` templates
- **macOS Only**: Uses AppleScript for OS control
- **No Screenshot**: Template for screenshots not implemented yet

## 🏆 Next Steps

1. ✅ Added Anthropic API integration for more accurate language planning
2. ✅ Implemented compound command templates (`open_app_and_url`)
3. ✅ Set up robust virtual environment with dependency management
4. ⏳ Add undo functionality
5. ⏳ Enhance context memory
6. ⏳ Add more OS actions (screenshots, window management, etc.)

Built with ❤️ for HackMIT 2025 Weekend Hackathon
