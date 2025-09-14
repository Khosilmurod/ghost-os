#!/bin/bash
# Complex AI OS Agent Demo with Visual Feedback

echo "🤖 AI OS Agent - Complex Task Demo with Visual Feedback"
echo "===================================================="
echo ""

# Set up paths
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
VENV_BIN="$SCRIPT_DIR/venv/bin/python"

echo "🌐 Demo 1: Complex web task - Google Calendar event"
echo "Task: 'Go to Google Calendar and create an event for tomorrow at 2pm called Meeting'"
echo "Running: ALLOW_AGENT=1 $VENV_BIN -m ai-os-agent.agent.main feedback \"Go to Google Calendar and create an event for tomorrow at 2pm called Meeting\" --apply"
echo ""
read -p "Press Enter to start this demo (or Ctrl+C to skip)..."
ALLOW_AGENT=1 $VENV_BIN -m ai-os-agent.agent.main feedback "Go to Google Calendar and create an event for tomorrow at 2pm called Meeting" --apply
echo ""

echo "📝 Demo 2: Multi-step document task"
echo "Task: 'Open TextEdit, create a new document, type Hello World, and save it to Desktop as demo.txt'"
echo "Running: ALLOW_AGENT=1 $VENV_BIN -m ai-os-agent.agent.main feedback \"Open TextEdit, create a new document, type Hello World, and save it to Desktop as demo.txt\" --apply"
echo ""
read -p "Press Enter to start this demo (or Ctrl+C to skip)..."
ALLOW_AGENT=1 $VENV_BIN -m ai-os-agent.agent.main feedback "Open TextEdit, create a new document, type Hello World, and save it to Desktop as demo.txt" --apply
echo ""

echo "🔍 Demo 3: Research task with feedback"
echo "Task: 'Go to Google, search for HackMIT 2025, and open the first result'"
echo "Running: ALLOW_AGENT=1 $VENV_BIN -m ai-os-agent.agent.main feedback \"Go to Google, search for HackMIT 2025, and open the first result\" --apply"
echo ""
read -p "Press Enter to start this demo (or Ctrl+C to skip)..."
ALLOW_AGENT=1 $VENV_BIN -m ai-os-agent.agent.main feedback "Go to Google, search for HackMIT 2025, and open the first result" --apply
echo ""

echo "📧 Demo 4: Email composition task"
echo "Task: 'Open Gmail, compose an email to test@example.com with subject Test and body Hello from AI'"
echo "Running: ALLOW_AGENT=1 $VENV_BIN -m ai-os-agent.agent.main feedback \"Open Gmail, compose an email to test@example.com with subject Test and body Hello from AI\" --apply"
echo ""
read -p "Press Enter to start this demo (or Ctrl+C to skip)..."
ALLOW_AGENT=1 $VENV_BIN -m ai-os-agent.agent.main feedback "Open Gmail, compose an email to test@example.com with subject Test and body Hello from AI" --apply
echo ""

echo "🎉 Complex Task Demo Complete!"
echo ""
echo "Your agent now has:"
echo "  • Visual feedback loop - can see and react to screen changes"
echo "  • Multi-step task execution with replanning"
echo "  • Context-aware decision making"
echo "  • Error detection and recovery"
echo "  • Real-time adaptation to UI changes"
echo ""
echo "Key features:"
echo "  📹 Continuous screen monitoring"
echo "  🧠 AI-powered replanning based on visual feedback"
echo "  🔄 Automatic retry and adaptation"
echo "  ✅ Task completion verification"
echo ""
echo "Perfect for hackathon demos! 🚀"
echo ""
echo "To test your own complex tasks:"
echo "  ALLOW_AGENT=1 $VENV_BIN -m ai-os-agent.agent.main feedback \"your complex task\" --apply"
