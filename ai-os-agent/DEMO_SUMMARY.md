# AI OS Agent - HackMIT 2025 MVP 🚀

## What We Built

A natural language AI agent that can control your macOS safely and intelligently. Think of it as "ChatGPT for your OS" - you tell it what you want in plain English, and it executes the actions for you.

## Key Features

### ✨ Natural Language Understanding
- **WITH API Key**: Full LLM-powered understanding of any command
- **WITHOUT API Key**: Smart template matching for common actions like:
  - "open chrome and go to github.com" → Opens Chrome + navigates
  - "open finder" → Opens Finder with new window
  - "go to hackmit.org" → Opens browser and navigates

### 🔒 Safety First
- **Sandbox Mode**: Restricts actions to safe apps and paths
- **Dry Run Mode**: Preview actions before execution
- **Apply Mode**: Requires explicit `ALLOW_AGENT=1` flag
- **Undo Support**: Infrastructure for reversing file operations

### 📊 Smart Features
- **State Tracking**: Remembers last app, URL, and session history
- **Beautiful CLI**: Rich formatting with progress indicators
- **Extensible Actions**: 8 action types (open_app, type_text, open_url, etc.)

## Quick Demo Commands

```bash
# Navigate to the agent directory
cd /Users/khosilmurod/Desktop/new_temp/ghost_os/ai-os-agent

# 1. Check what the agent can do
../.venv/bin/python -m agent.main --help

# 2. See safety restrictions
../.venv/bin/python -m agent.main sandbox

# 3. Generate a plan (safe - just shows what it would do)
../.venv/bin/python -m agent.main plan "open chrome and go to hackmit.org"

# 4. Dry run (safe - simulates execution)
../.venv/bin/python -m agent.main run "open chrome and go to hackmit.org"

# 5. Actually execute (requires permission)
ALLOW_AGENT=1 ../.venv/bin/python -m agent.main run "open chrome and go to hackmit.org" --apply

# 6. Check agent state
../.venv/bin/python -m agent.main state
```

## Architecture Highlights

- **Modular Design**: Separate planner, executor, guards, and action modules
- **Type Safety**: Full Pydantic validation for all actions
- **Extensible**: Easy to add new action types or integrations
- **Production Ready**: Logging, error handling, state persistence

## What's Next?

1. **Add API Key**: Get full natural language understanding
2. **More Actions**: Screenshots, window management, advanced typing
3. **Memory**: Long-term context and preference learning
4. **Voice Control**: "Hey Agent, open my homework folder"

## The Vision

This MVP demonstrates that we can build a safe, intelligent OS assistant that understands natural language and executes complex workflows. Perfect for:
- Accessibility (hands-free computing)
- Automation (repetitive tasks)
- Learning (watch how power users work)
- Productivity (natural language shortcuts)

Built with ❤️ for HackMIT 2025
