#!/bin/bash
# AI OS Agent Demo Script

echo "🤖 AI OS Agent Demo"
echo "=================="
echo ""

# Set up paths
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
VENV_BIN="$SCRIPT_DIR/venv/bin/python"

echo "📋 Demo 1: Show available commands"
echo "Running: $VENV_BIN -m ai-os-agent.agent.main --help"
echo ""
$VENV_BIN -m ai-os-agent.agent.main --help
echo ""

echo "🔒 Demo 2: Check sandbox configuration"
echo "Running: $VENV_BIN -m ai-os-agent.agent.main sandbox"
echo ""
$VENV_BIN -m ai-os-agent.agent.main sandbox
echo ""

echo "🌐 Demo 3: Generate a plan for a compound command (open Chrome and go to GitHub)"
echo "Running: $VENV_BIN -m ai-os-agent.agent.main plan \"open chrome and go to github.com\""
echo ""
$VENV_BIN -m ai-os-agent.agent.main plan "open chrome and go to github.com"
echo ""

echo "✅ Demo 4: Execute the plan (dry run, safe preview)"
echo "Running: $VENV_BIN -m ai-os-agent.agent.main run \"open chrome and go to github.com\""
echo ""
$VENV_BIN -m ai-os-agent.agent.main run "open chrome and go to github.com"
echo ""

echo "⚡ Demo 5: Actually execute the plan (requires permission)"
echo "Running: ALLOW_AGENT=1 $VENV_BIN -m ai-os-agent.agent.main run \"open chrome and go to github.com\" --apply"
echo ""
ALLOW_AGENT=1 $VENV_BIN -m ai-os-agent.agent.main run "open chrome and go to github.com" --apply
echo ""

echo "📊 Demo 6: Check agent state"
echo "Running: $VENV_BIN -m ai-os-agent.agent.main state"
echo ""
$VENV_BIN -m ai-os-agent.agent.main state
echo ""

echo "🎉 Demo complete!"
echo ""
echo "To execute your own plans for real, use:"
echo "  ALLOW_AGENT=1 $VENV_BIN -m ai-os-agent.agent.main run \"your command\" --apply"
echo ""
echo "Example:"
echo "  cd $SCRIPT_DIR"
echo "  ALLOW_AGENT=1 $VENV_BIN -m ai-os-agent.agent.main run \"open chrome and go to hackmit.org\" --apply"
