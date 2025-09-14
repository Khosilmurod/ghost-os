#!/bin/bash

echo "🎬 AI OS Agent - Visual Feedback System Demo"
echo "============================================="
echo ""
echo "This demo shows the complete visual feedback loop system"
echo "The agent can see the screen, execute actions, and adapt based on what it observes"
echo ""

cd /Users/khosilmurod/Desktop/new_temp/ghost_os
source venv/bin/activate

echo "🔄 Demo 1: Basic Visual Task"
echo "Task: Take a screenshot and analyze text on screen"
echo "This demonstrates: Screenshot capture + OCR text recognition + feedback"
echo ""
read -p "Press Enter to start Demo 1..."

export ALLOW_AGENT=1
python -m ai-os-agent.agent.main feedback "Take a screenshot and analyze what text is visible on the screen" --apply --max-iterations 5

echo ""
echo "✅ Demo 1 Complete!"
echo ""

echo "🔄 Demo 2: Complex Multi-step Task" 
echo "Task: Find and open Calculator app"
echo "This demonstrates: Visual navigation + app launching + dynamic adaptation"
echo ""
read -p "Press Enter to start Demo 2..."

python -m ai-os-agent.agent.main feedback "Open the Calculator app" --apply --max-iterations 10

echo ""
echo "✅ Demo 2 Complete!"
echo ""

echo "🔄 Demo 3: Interactive Task with Feedback"
echo "Task: Open System Preferences and navigate to display settings"
echo "This demonstrates: Multi-step navigation + real-time feedback + adaptation"
echo ""
read -p "Press Enter to start Demo 3..."

python -m ai-os-agent.agent.main feedback "Open System Preferences and go to Display settings" --apply --max-iterations 15

echo ""
echo "✅ All Demos Complete!"
echo ""
echo "🎯 Key Features Demonstrated:"
echo "  ✅ Visual screen capture and analysis"
echo "  ✅ OCR text recognition and understanding" 
echo "  ✅ Real-time feedback loops and adaptation"
echo "  ✅ Multi-step task execution with monitoring"
echo "  ✅ Dynamic replanning based on observations"
echo "  ✅ Complex UI navigation and interaction"
echo ""
echo "🚀 Your AI OS Agent with visual feedback is ready!"
echo "Try: ALLOW_AGENT=1 python -m ai-os-agent.agent.main feedback \"YOUR_TASK\" --apply"
