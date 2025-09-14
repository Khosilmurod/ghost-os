#!/bin/bash
# Visual AI OS Agent Demo Script

echo "🤖 AI OS Agent - Visual Demo"
echo "============================"
echo ""

# Set up paths
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
VENV_BIN="$SCRIPT_DIR/venv/bin/python"

echo "📸 Demo 1: Take a screenshot"
echo "Running: $VENV_BIN -m ai-os-agent.agent.main run \"take a screenshot\" --apply"
echo ""
ALLOW_AGENT=1 $VENV_BIN -m ai-os-agent.agent.main run "take a screenshot" --apply
echo ""

echo "🔍 Demo 2: Find text on screen (dry run)"
echo "Running: $VENV_BIN -m ai-os-agent.agent.main run \"find text 'Finder'\" --dry-run"
echo ""
$VENV_BIN -m ai-os-agent.agent.main run "find text 'Finder'" --dry-run
echo ""

echo "🖱️  Demo 3: Click on text element"
echo "Running: $VENV_BIN -m ai-os-agent.agent.main run \"click on text 'Finder'\" --apply"
echo ""
ALLOW_AGENT=1 $VENV_BIN -m ai-os-agent.agent.main run "click on text 'Finder'" --apply
echo ""

echo "📍 Demo 4: Move mouse to coordinates"
echo "Running: $VENV_BIN -m ai-os-agent.agent.main run \"move mouse to 500,400\" --apply"
echo ""
ALLOW_AGENT=1 $VENV_BIN -m ai-os-agent.agent.main run "move mouse to 500,400" --apply
echo ""

echo "🎯 Demo 5: Click at specific coordinates"
echo "Running: $VENV_BIN -m ai-os-agent.agent.main run \"click at 500,400\" --apply"
echo ""
ALLOW_AGENT=1 $VENV_BIN -m ai-os-agent.agent.main run "click at 500,400" --apply
echo ""

echo "🌐 Demo 6: Complex visual workflow - Open Safari and search"
echo "Running: Complex visual interaction demo"
echo ""
ALLOW_AGENT=1 $VENV_BIN -m ai-os-agent.agent.main plan "open safari, wait 2 seconds, take a screenshot, then click on text 'Search'"
echo ""

echo "🎉 Visual Demo Complete!"
echo ""
echo "Your agent can now:"
echo "  • Take screenshots of the screen"
echo "  • Find text elements using OCR"
echo "  • Click on UI elements by text"
echo "  • Move mouse to specific coordinates"
echo "  • Click at exact pixel locations"
echo "  • Work with visual feedback loops"
echo ""
echo "To test custom visual commands:"
echo "  ALLOW_AGENT=1 $VENV_BIN -m ai-os-agent.agent.main run \"your visual command\" --apply"
