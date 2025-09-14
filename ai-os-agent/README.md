# 🤖 AI OS Agent

Transform natural language commands into safe, structured OS actions on macOS.

## 🚀 MVP Features

- **Natural Language → Action Plan**: Convert plain English to structured JSON actions
- **Safe Execution**: Dry-run by default, apply with explicit permission
- **File Operations**: Rename, move files with undo support  
- **App Control**: Open/focus Chrome, Finder, Preview
- **Browser Actions**: New tabs, navigate URLs, type in search
- **Keyboard Control**: Send key combinations and text input

## 🛠️ Quick Start

```bash
# Setup
cp .env.example .env
# Add your OpenAI/Anthropic API key to .env
make install

# Plan a command (dry-run)
python -m agent.main plan "rename newest pdf in downloads to hackmit.pdf"

# Execute with permission
ALLOW_AGENT=1 python -m agent.main run "rename newest pdf in downloads to hackmit.pdf" --apply

# Undo last file operation
python -m agent.main undo
```

## 🎯 Demo Commands

```bash
# File operations
make demo-file

# Browser workflow  
make demo-browser

# Undo operations
make demo-undo
```

## 🔒 Safety Features

- **Allowlists**: Only whitelisted apps and paths
- **Step limits**: Maximum 15 actions per plan
- **Dry-run default**: Must explicitly enable execution
- **Undo logging**: Revert file operations
- **Sandbox paths**: Restricted to safe directories

## 📁 Supported Actions

| Action | Description | Example |
|--------|-------------|---------|
| `open_app` | Launch application | `open_app: Google Chrome` |
| `focus_app` | Bring app to front | `focus_app: Finder` |
| `new_tab` | Open new browser tab | `new_tab` |
| `open_url` | Navigate to URL | `open_url: https://hackmit.org` |
| `type_text` | Type text | `type_text: hello world` |
| `key` | Send key combo | `key: CMD+L` |
| `rename_file` | Rename file | `rename_file: old.pdf -> new.pdf` |
| `move_file` | Move file | `move_file: ~/Downloads/file.pdf -> ~/Documents` |
| `wait` | Pause execution | `wait: 2s` |

## 🎪 HackMIT Demo Flows

### 1. File Management
```bash
agent run "rename the newest PDF in Downloads to hackmit.pdf and move it to Documents" --apply
```

### 2. Browser Navigation  
```bash
agent run "open Chrome, new tab, go to hackmit.org" --apply
```

### 3. Follow-up Commands
```bash
agent run "Save this page as PDF to Desktop/demo"
# Uses context: knows Chrome is open, current page
```

## ⚙️ Configuration

- `config/allowlists.yaml`: Apps, paths, forbidden keys
- `config/settings.yaml`: Model, timeouts, safety settings  
- `.env`: API keys and environment variables

## 🔧 Development

```bash
make lint      # Check code style
make format    # Format code
make setup     # Install dependencies
```

## 🏗️ Architecture

```
agent/
├── planner/     # Natural language → JSON plans
├── exec/        # Execute actions safely  
├── state/       # Persistent state & undo
└── utils/       # AppleScript & shell helpers
```

Built for weekend hackathons. Ship fast, impress judges. 🏆
