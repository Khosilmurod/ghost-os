#!/usr/bin/env python3
"""
Smart Hybrid AI Web Agent - Improved version with loop detection and direct URL navigation
"""
import os
import time
import json
import subprocess
import base64
from datetime import datetime
from pathlib import Path
from anthropic import Anthropic
from PIL import Image
import webbrowser

class SmartHybridAgent:
    def __init__(self):
        self.client = Anthropic()
        self.screenshots_dir = Path("screenshots")
        self.screenshots_dir.mkdir(exist_ok=True)
        self.extraction_file = "intelligent_extraction.txt"
        self.last_coordinates = None
        self.coordinate_repeat_count = 0
        self.max_repeats = 3
        
    def take_screenshot(self) -> str:
        """Take screenshot and return path"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        screenshot_path = self.screenshots_dir / f"screen_{timestamp}.png"
        
        subprocess.run([
            "screencapture", "-x", str(screenshot_path)
        ])
        
        print(f"📸 Screenshot: {screenshot_path}")
        return str(screenshot_path)
    
    def analyze_with_ai(self, screenshot_path: str, objective: str, step: int, max_steps: int) -> dict:
        """Use Claude to analyze screenshot and return navigation instructions"""
        
        # Read and encode image
        with open(screenshot_path, "rb") as image_file:
            image_data = base64.b64encode(image_file.read()).decode('utf-8')
        
        # Enhanced navigation prompt with loop detection
        prompt = f"""
        You are analyzing a screenshot for web navigation. Goal: {objective}
        
        Current step {step}/{max_steps}.
        
        CRITICAL INSTRUCTIONS:
        1. If this looks like GitHub but not starred repos page, navigate directly via URL
        2. For GitHub stars, the URL should be: https://github.com/stars
        3. If we seem stuck in a loop, recommend typing a new URL
        4. Look for profile dropdown menus for "Your stars" links
        5. Avoid repeatedly clicking the same elements
        
        Analyze the image and respond with JSON:
        {{
            "page_type": "github_homepage|repository_list|starred_repos|instagram_homepage|etc",
            "strategy": "What to do next - be specific about URLs if needed",
            "action": "click|type|navigate_url|scroll",
            "target": {{
                "coordinates": [x, y],
                "description": "What element to interact with",
                "confidence": 0.9,
                "url": "https://example.com (if action is navigate_url)"
            }},
            "reasoning": "Why this action will help achieve the goal"
        }}
        
        If you detect we're in a loop or stuck, suggest navigate_url action instead of clicking.
        """
        
        try:
            message = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1000,
                messages=[{
                    "role": "user", 
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": image_data}}
                    ]
                }]
            )
            
            # Parse JSON response - handle different content types
            response_text = ""
            for content_block in message.content:
                if hasattr(content_block, 'text') and content_block.type == 'text':
                    response_text += content_block.text
            
            # Clean up response if it has markdown formatting
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]
            
            response = json.loads(response_text.strip())
            
            print(f"\n🧠 AI Analysis:")
            print(f"   Page: {response.get('page_type', 'unknown')}")
            print(f"   Strategy: {response.get('strategy', 'Not specified')}")
            print(f"🤖 AI Reasoning: {response.get('reasoning', 'Not provided')}")
            
            return response
            
        except Exception as e:
            print(f"❌ AI analysis failed: {e}")
            return {
                "page_type": "unknown",
                "strategy": "fallback", 
                "action": "navigate_url",
                "target": {
                    "url": "https://github.com/stars",
                    "description": "Navigate to GitHub stars directly",
                    "confidence": 0.8
                },
                "reasoning": "AI analysis failed, using fallback URL navigation"
            }
    
    def click_coordinates(self, x: int, y: int, description: str = "") -> bool:
        """Click at specific coordinates using AppleScript"""
        
        # Check for coordinate repetition
        current_coords = (x, y)
        if current_coords == self.last_coordinates:
            self.coordinate_repeat_count += 1
            if self.coordinate_repeat_count >= self.max_repeats:
                print(f"🔄 Detected loop! Clicked {current_coords} {self.coordinate_repeat_count} times")
                return False
        else:
            self.coordinate_repeat_count = 0
            self.last_coordinates = current_coords
        
        try:
            script = f'tell application "System Events" to click at {{{x}, {y}}}'
            subprocess.run(['osascript', '-e', script], check=True)
            print(f"🖱️  Clicking at ({x}, {y}) - {description}")
            time.sleep(1.5)  # Wait for page to respond
            return True
        except subprocess.CalledProcessError:
            print(f"❌ Failed to click at ({x}, {y})")
            return False
    
    def navigate_to_url(self, url: str) -> bool:
        """Navigate directly to a URL"""
        try:
            print(f"🌐 Navigating to: {url}")
            webbrowser.open(url)
            time.sleep(3)  # Wait for page to load
            return True
        except Exception as e:
            print(f"❌ Failed to navigate to {url}: {e}")
            return False
    
    def type_text(self, text: str) -> bool:
        """Type text using AppleScript"""
        try:
            # First click the address bar
            subprocess.run(['osascript', '-e', 'tell application "System Events" to keystroke "l" using command down'], check=True)
            time.sleep(0.5)
            
            # Type the URL
            subprocess.run(['osascript', '-e', f'tell application "System Events" to keystroke "{text}"'], check=True)
            time.sleep(0.5)
            
            # Press Enter
            subprocess.run(['osascript', '-e', 'tell application "System Events" to keystroke return'], check=True)
            print(f"⌨️  Typed: {text}")
            time.sleep(2)
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to type text: {e}")
            return False
    
    def extract_repository_info(self, screenshot_path: str) -> str:
        """Extract repository information from the current page"""
        with open(screenshot_path, "rb") as image_file:
            image_data = base64.b64encode(image_file.read()).decode('utf-8')
        
        prompt = """
        Analyze this screenshot and extract all repository names you can see.
        Look for repository listings, starred repositories, or any GitHub repo names.
        
        Return a simple list of repository names, one per line.
        If no repositories are visible, return "No repositories found on this page."
        """
        
        try:
            message = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=500,
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": image_data}}
                    ]
                }]
            )
            
            # Parse extraction response
            extraction = ""
            for content_block in message.content:
                if hasattr(content_block, 'text') and content_block.type == 'text':
                    extraction += content_block.text
            extraction = extraction.strip()
            
            # Save to file
            with open(self.extraction_file, "a") as f:
                f.write(f"\n{datetime.now().isoformat()}: Repositories found:\n")
                f.write(f"{extraction}\n")
            
            print(f"📝 Extracted info: {extraction[:100]}...")
            return extraction
            
        except Exception as e:
            print(f"❌ Extraction failed: {e}")
            return "Extraction failed"
    
    def run_navigation(self, objective: str, max_steps: int = 20):
        """Main navigation loop with improved loop detection"""
        
        print("🚀 Starting Smart Hybrid AI Web Agent")
        print(f"🎯 Objective: {objective}")
        
        # Clear previous extraction file
        with open(self.extraction_file, "w") as f:
            f.write(f"Smart Hybrid Agent Log - {datetime.now().isoformat()}\n")
            f.write(f"Objective: {objective}\n")
        
        step = 0
        
        while step < max_steps:
            step += 1
            print(f"\n--- Step {step}/{max_steps} ---")
            
            # Take screenshot
            screenshot_path = self.take_screenshot()
            
            # Analyze with AI
            analysis = self.analyze_with_ai(screenshot_path, objective, step, max_steps)
            
            # Check if we found a loop
            if self.coordinate_repeat_count >= self.max_repeats:
                print("🔄 Loop detected! Trying direct URL navigation...")
                if "github" in objective.lower():
                    self.navigate_to_url("https://github.com/stars")
                self.coordinate_repeat_count = 0
                self.last_coordinates = None
                continue
            
            # Execute the recommended action
            action = analysis.get("action", "click")
            target = analysis.get("target", {})
            
            if action == "navigate_url":
                url = target.get("url", "https://github.com/stars")
                success = self.navigate_to_url(url)
                
            elif action == "type":
                text = target.get("text", "github.com/stars")
                success = self.type_text(text)
                
            elif action == "click":
                coords = target.get("coordinates", [100, 100])
                description = target.get("description", "Unknown element")
                success = self.click_coordinates(coords[0], coords[1], description)
                
            elif action == "scroll":
                # Simple scroll down
                subprocess.run(['osascript', '-e', 'tell application "System Events" to key code 125'], check=True)
                success = True
                
            else:
                print(f"❓ Unknown action: {action}")
                success = False
            
            if not success:
                print("❌ Action failed, trying alternative...")
                # Try direct URL as fallback
                if "github" in objective.lower():
                    self.navigate_to_url("https://github.com/stars")
            
            # Check for success indicators
            page_type = analysis.get("page_type", "")
            if "starred" in page_type or "stars" in page_type.lower():
                print("🎉 Found starred repositories page!")
                self.extract_repository_info(screenshot_path)
                
                # If first part done, move to Instagram
                if "instagram" in objective.lower():
                    print("🎯 Moving to Instagram part...")
                    self.navigate_to_url("https://instagram.com")
                    
            elif "instagram" in page_type and "soccer" in objective.lower():
                print("🎉 Found Instagram! Looking for soccer posts...")
                # Continue scrolling to find soccer content
                
            time.sleep(2)  # Brief pause between steps
        
        print(f"✅ Navigation completed after {step} steps")
        print(f"📋 Results saved to: {self.extraction_file}")

def main():
    """Main function"""
    # Load environment variables
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("❌ ANTHROPIC_API_KEY not found in environment variables")
        return
    
    objective = """
    Navigate to GitHub, find my starred repositories, extract the repository names and save them to a file.
    Then navigate to Instagram and scroll until you find a post about soccer.
    """
    
    agent = SmartHybridAgent()
    agent.run_navigation(objective.strip(), max_steps=25)

if __name__ == "__main__":
    main()
