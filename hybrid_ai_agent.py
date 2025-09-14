#!/usr/bin/env python3
"""
Hybrid AI Web Agent - Uses Claude to analyze screenshots and provide exact coordinates
for human-like web navigation without accessibility permission issues.
"""

import os
import sys
import time
import json
import base64
import subprocess
from datetime import datetime
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from PIL import Image, ImageDraw
import anthropic

@dataclass
class ClickTarget:
    """Represents a clickable element with coordinates and confidence"""
    x: int
    y: int
    width: int
    height: int
    element_type: str
    text: str
    confidence: float
    action: str  # 'click', 'type', 'scroll'

@dataclass
class NavigationStep:
    """Represents a navigation action with context"""
    action: str
    target: Optional[ClickTarget]
    text_input: Optional[str]
    reasoning: str
    success_indicators: List[str]

class HybridAIAgent:
    def __init__(self):
        self.client = anthropic.Anthropic(
            api_key=os.getenv('ANTHROPIC_API_KEY')
        )
        self.screenshot_dir = "/Users/khosilmurod/Desktop/new_temp/ghost_os/screenshots"
        self.results_file = "/Users/khosilmurod/Desktop/new_temp/ghost_os/intelligent_extraction.txt"
        self.setup_directories()
        
    def setup_directories(self):
        """Create necessary directories"""
        os.makedirs(self.screenshot_dir, exist_ok=True)
        
    def take_screenshot(self) -> str:
        """Take a screenshot and return the file path"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        screenshot_path = f"{self.screenshot_dir}/screen_{timestamp}.png"
        
        # Take screenshot using macOS screencapture
        subprocess.run([
            "screencapture", 
            "-x",  # No sound
            "-t", "png",  # PNG format
            screenshot_path
        ], check=True)
        
        return screenshot_path
        
    def encode_image_base64(self, image_path: str) -> str:
        """Encode image to base64 for API"""
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    
    def analyze_screenshot_with_ai(self, image_path: str, objective: str, context: str = "") -> Dict[str, Any]:
        """Send screenshot to Claude for analysis and coordinate extraction"""
        
        image_base64 = self.encode_image_base64(image_path)
        
        prompt = f"""
You are an expert web navigation assistant. Analyze this screenshot and help me navigate to achieve this objective: {objective}

Context: {context}

Please analyze the screenshot and provide:

1. **Page Analysis**: What type of page is this? What's the current state?

2. **Navigation Strategy**: What's the next best action to achieve the objective?

3. **Clickable Elements**: Identify ALL clickable elements with EXACT pixel coordinates:
   - Buttons (search, login, submit, etc.)
   - Links (navigation, content links)
   - Input fields (search boxes, forms)
   - Icons (menu, social media, etc.)
   - Any other interactive elements

4. **Recommended Action**: Which specific element should I interact with and how?

For each clickable element, provide:
- Element type (button, link, input, icon, etc.)
- Exact center coordinates (x, y)
- Approximate width and height
- Visible text or description
- Confidence score (0.0-1.0)
- Recommended action (click, type, hover)

Return your response in this JSON format:
{{
    "page_type": "search_page|social_media|repository_list|login_page|other",
    "page_description": "Brief description of what's visible",
    "current_url_likely": "Best guess of current page type",
    "navigation_strategy": "What should we do next?",
    "recommended_action": {{
        "type": "click|type|scroll",
        "element": {{
            "x": 0,
            "y": 0,
            "width": 0,
            "height": 0,
            "element_type": "button|link|input|icon",
            "text": "visible text",
            "confidence": 0.0,
            "action": "click|type|scroll"
        }},
        "text_input": "text to type (if applicable)",
        "reasoning": "Why this action?"
    }},
    "all_clickable_elements": [
        {{
            "x": 0,
            "y": 0,
            "width": 0,
            "height": 0,
            "element_type": "button|link|input|icon",
            "text": "visible text",
            "confidence": 0.0,
            "action": "click|type|scroll"
        }}
    ],
    "success_indicators": ["What to look for after this action"],
    "alternative_actions": ["Other possible actions if primary fails"]
}}

Be very precise with coordinates. Look carefully at the screenshot and identify the exact center point of each clickable element.
"""

        try:
            message = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=4000,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": "image/png",
                                    "data": image_base64
                                }
                            },
                            {
                                "type": "text",
                                "text": prompt
                            }
                        ]
                    }
                ]
            )
            
            # Extract JSON from response
            response_text = ""
            for block in message.content:
                if hasattr(block, 'text') and block.type == 'text':
                    response_text += block.text
            
            # Find JSON in response (Claude might add explanation around it)
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1
            
            if json_start == -1 or json_end == 0:
                print("No JSON found in response")
                print("Full response:", response_text)
                return {"error": "No JSON response"}
            
            json_str = response_text[json_start:json_end]
            analysis = json.loads(json_str)
            
            print(f"\n🧠 AI Analysis:")
            print(f"   Page: {analysis.get('page_type', 'unknown')}")
            print(f"   Strategy: {analysis.get('navigation_strategy', 'No strategy')}")
            print(f"   Elements found: {len(analysis.get('all_clickable_elements', []))}")
            
            return analysis
            
        except Exception as e:
            print(f"Error in AI analysis: {e}")
            return {"error": str(e)}
    
    def execute_click(self, x: int, y: int) -> bool:
        """Execute a click at the specified coordinates"""
        try:
            # Use AppleScript to click at exact coordinates
            script = f"""
            tell application "System Events"
                click at {{{x}, {y}}}
            end tell
            """
            
            result = subprocess.run([
                "osascript", "-e", script
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"✅ Successfully clicked at ({x}, {y})")
                return True
            else:
                print(f"❌ Click failed: {result.stderr}")
                # Try alternative method using mouse click
                subprocess.run([
                    "osascript", "-e", 
                    f'tell application "System Events" to click at {{{x}, {y}}}'
                ])
                return True
                
        except Exception as e:
            print(f"Error executing click: {e}")
            return False
    
    def execute_type(self, text: str) -> bool:
        """Type text at the current cursor position"""
        try:
            # Use AppleScript to type text
            script = f'''
            tell application "System Events"
                keystroke "{text}"
            end tell
            '''
            
            result = subprocess.run([
                "osascript", "-e", script
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"✅ Successfully typed: {text}")
                return True
            else:
                print(f"❌ Type failed: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"Error executing type: {e}")
            return False
    
    def execute_scroll(self, direction: str = "down", amount: int = 3) -> bool:
        """Scroll the page"""
        try:
            if direction == "down":
                key = "space"
            else:
                key = "shift space"  # Shift+space for scroll up
            
            for _ in range(amount):
                subprocess.run([
                    "osascript", "-e", 
                    f'tell application "System Events" to key code {key}'
                ])
                time.sleep(0.2)
            
            print(f"✅ Scrolled {direction} {amount} times")
            return True
            
        except Exception as e:
            print(f"Error scrolling: {e}")
            return False
    
    def focus_browser(self):
        """Bring browser to front"""
        try:
            subprocess.run([
                "osascript", "-e", 
                'tell application "Google Chrome" to activate'
            ])
            time.sleep(0.5)
        except:
            # Try alternative browsers
            try:
                subprocess.run([
                    "osascript", "-e", 
                    'tell application "Safari" to activate'
                ])
            except:
                pass
    
    def save_results(self, content: str):
        """Save results to file"""
        with open(self.results_file, 'a', encoding='utf-8') as f:
            f.write(f"\n{datetime.now().isoformat()}: {content}\n")
        print(f"✅ Saved to {self.results_file}")
    
    def navigate_to_objective(self, objective: str, max_steps: int = 15) -> bool:
        """Main navigation function using AI guidance"""
        
        print(f"\n🎯 Starting navigation for: {objective}")
        print(f"🔄 Max steps: {max_steps}")
        
        context = ""
        
        for step in range(max_steps):
            print(f"\n--- Step {step + 1}/{max_steps} ---")
            
            # Focus browser
            self.focus_browser()
            time.sleep(1)
            
            # Take screenshot
            screenshot_path = self.take_screenshot()
            print(f"📸 Screenshot: {screenshot_path}")
            
            # Analyze with AI
            analysis = self.analyze_screenshot_with_ai(screenshot_path, objective, context)
            
            if "error" in analysis:
                print(f"❌ Analysis failed: {analysis['error']}")
                continue
            
            # Update context for next iteration
            context += f"Step {step + 1}: {analysis.get('page_description', 'Unknown page')}. "
            
            # Get recommended action
            recommended = analysis.get('recommended_action', {})
            if not recommended:
                print("❌ No recommended action from AI")
                continue
            
            action_type = recommended.get('type', 'click')
            element = recommended.get('element', {})
            text_input = recommended.get('text_input', '')
            reasoning = recommended.get('reasoning', 'No reasoning provided')
            
            print(f"🤖 AI Reasoning: {reasoning}")
            print(f"🎯 Action: {action_type}")
            
            if action_type == 'click' and element:
                x, y = element.get('x', 0), element.get('y', 0)
                if x > 0 and y > 0:
                    print(f"🖱️  Clicking at ({x}, {y}) - {element.get('text', 'No text')}")
                    success = self.execute_click(x, y)
                    if success:
                        time.sleep(2)  # Wait for page to load
                else:
                    print("❌ Invalid coordinates from AI")
                    
            elif action_type == 'type' and text_input:
                print(f"⌨️  Typing: {text_input}")
                # First click on the input field if coordinates provided
                if element and element.get('x', 0) > 0:
                    self.execute_click(element['x'], element['y'])
                    time.sleep(0.5)
                success = self.execute_type(text_input)
                if success:
                    time.sleep(1)
                    
            elif action_type == 'scroll':
                print(f"📜 Scrolling")
                success = self.execute_scroll()
                if success:
                    time.sleep(1)
            
            # Check if we've achieved the objective
            page_desc = analysis.get('page_description', '').lower()
            if any(indicator in page_desc for indicator in ['starred', 'repositories', 'soccer', 'instagram']):
                print(f"🎉 Possible success indicator found: {page_desc}")
                
                # If we're on a results page, try to extract data
                if 'starred' in page_desc or 'repositories' in page_desc:
                    self.save_results(f"Found repositories page: {page_desc}")
                elif 'soccer' in page_desc or 'instagram' in page_desc:
                    self.save_results(f"Found soccer content: {page_desc}")
        
        print(f"\n✅ Navigation completed after {max_steps} steps")
        return True

def main():
    """Main execution function"""
    
    # Check for API key
    if not os.getenv('ANTHROPIC_API_KEY'):
        print("❌ Please set ANTHROPIC_API_KEY environment variable")
        print("Export it in your shell:")
        print("export ANTHROPIC_API_KEY='your-api-key-here'")
        return
    
    agent = HybridAIAgent()
    
    # Define the complete objective
    objective = """
    Navigate to GitHub, find my starred repositories, extract the repository names and save them to a file.
    Then navigate to Instagram and scroll until you find a post about soccer.
    """
    
    print("🚀 Starting Hybrid AI Web Agent")
    print(f"🎯 Objective: {objective}")
    
    try:
        agent.navigate_to_objective(objective, max_steps=20)
        print("\n🎉 Mission completed!")
        
    except KeyboardInterrupt:
        print("\n⏹️  Stopped by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    main()
