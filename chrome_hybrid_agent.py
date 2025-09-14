#!/usr/bin/env python3
"""
Enhanced Chrome Hybrid AI Web Agent - Uses Chrome specifically with improved features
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

class ChromeHybridAgent:
    def __init__(self):
        self.client = Anthropic()
        self.screenshots_dir = Path("screenshots")
        self.screenshots_dir.mkdir(exist_ok=True)
        self.extraction_file = "intelligent_extraction.txt"
        self.last_coordinates = None
        self.coordinate_repeat_count = 0
        self.max_repeats = 3
        self.instagram_scroll_count = 0
        self.max_instagram_scrolls = 15  # Timeout after 15 scrolls
        
    def open_chrome(self, url: str) -> bool:
        """Open URL in Chrome specifically"""
        try:
            print(f"🌐 Opening Chrome with: {url}")
            # Use Chrome specifically (not default browser)
            subprocess.run([
                "open", "-a", "Google Chrome", url
            ], check=True)
            time.sleep(3)  # Wait for Chrome to load
            
            # Bring Chrome to front
            subprocess.run([
                'osascript', '-e', 
                'tell application "Google Chrome" to activate'
            ], check=True)
            time.sleep(1)
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to open Chrome: {e}")
            return False
    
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
        
        # Enhanced navigation prompt with Chrome-specific instructions
        prompt = f"""
        You are analyzing a Chrome browser screenshot for web navigation. Goal: {objective}
        
        Current step {step}/{max_steps}.
        
        CRITICAL INSTRUCTIONS:
        1. We're using Google Chrome browser specifically
        2. For GitHub stars: navigate to https://github.com/stars
        3. For Instagram: navigate to https://instagram.com
        4. If stuck in loops, recommend direct URL navigation
        5. Look for soccer-related content on Instagram (keywords: soccer, football, goal, match, team, player)
        6. Avoid clicking same coordinates repeatedly
        
        INSTAGRAM SPECIFIC:
        - Look for posts with soccer/football content
        - Check captions, images, and hashtags
        - If you see soccer content, mark it as found
        
        Analyze the image and respond with JSON:
        {{
            "page_type": "chrome_browser|github_homepage|starred_repos|instagram_homepage|instagram_feed|soccer_post_found|etc",
            "strategy": "What to do next - be specific",
            "action": "click|scroll|navigate_url|type|soccer_found",
            "target": {{
                "coordinates": [x, y],
                "description": "What element to interact with",
                "confidence": 0.9,
                "url": "https://example.com (if action is navigate_url)"
            }},
            "reasoning": "Why this action will help achieve the goal",
            "soccer_detected": true/false,
            "soccer_description": "Description of soccer content if found"
        }}
        
        If you see soccer content, use action "soccer_found" instead of continuing to scroll.
        """
        
        try:
            # Use the newer Claude model
            message = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",  # Updated model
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
            
            # Check for soccer detection
            if response.get('soccer_detected'):
                print(f"⚽ Soccer content detected: {response.get('soccer_description', 'Soccer post found!')}")
            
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
                "reasoning": "AI analysis failed, using fallback URL navigation",
                "soccer_detected": False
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
            # Make sure Chrome is active first
            subprocess.run([
                'osascript', '-e', 
                'tell application "Google Chrome" to activate'
            ], check=True)
            time.sleep(0.5)
            
            # Click at coordinates
            script = f'tell application "System Events" to click at {{{x}, {y}}}'
            subprocess.run(['osascript', '-e', script], check=True)
            print(f"🖱️  Clicking at ({x}, {y}) - {description}")
            time.sleep(1.5)  # Wait for page to respond
            return True
        except subprocess.CalledProcessError:
            print(f"❌ Failed to click at ({x}, {y})")
            return False
    
    def navigate_to_url_chrome(self, url: str) -> bool:
        """Navigate to URL in Chrome using address bar"""
        try:
            print(f"🌐 Navigating Chrome to: {url}")
            
            # Activate Chrome
            subprocess.run([
                'osascript', '-e', 
                'tell application "Google Chrome" to activate'
            ], check=True)
            time.sleep(0.5)
            
            # Focus address bar (Cmd+L)
            subprocess.run([
                'osascript', '-e', 
                'tell application "System Events" to keystroke "l" using command down'
            ], check=True)
            time.sleep(0.5)
            
            # Type the URL
            subprocess.run([
                'osascript', '-e', 
                f'tell application "System Events" to keystroke "{url}"'
            ], check=True)
            time.sleep(0.5)
            
            # Press Enter
            subprocess.run([
                'osascript', '-e', 
                'tell application "System Events" to keystroke return'
            ], check=True)
            
            print(f"⌨️  Typed URL: {url}")
            time.sleep(3)  # Wait for page to load
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to navigate to {url}: {e}")
            # Fallback: try opening new tab
            return self.open_chrome(url)
    
    def scroll_page(self) -> bool:
        """Scroll down the page"""
        try:
            # Make sure Chrome is active
            subprocess.run([
                'osascript', '-e', 
                'tell application "Google Chrome" to activate'
            ], check=True)
            time.sleep(0.5)
            
            # Scroll down using page down key
            subprocess.run([
                'osascript', '-e', 
                'tell application "System Events" to key code 121'  # Page Down
            ], check=True)
            print("📜 Scrolling down...")
            time.sleep(2)
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to scroll: {e}")
            return False
    
    def extract_repository_info(self, screenshot_path: str) -> str:
        """Extract repository information from the current page"""
        with open(screenshot_path, "rb") as image_file:
            image_data = base64.b64encode(image_file.read()).decode('utf-8')
        
        prompt = """
        Analyze this GitHub screenshot and extract ALL repository names you can see.
        Look for:
        - Repository listings with owner/repo format (like "username/repository-name")
        - Starred repositories
        - Any GitHub repo names visible
        
        Return ONLY a simple list of repository names in this format:
        owner/repository-name
        owner/another-repo
        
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
                f.write(f"\n{datetime.now().isoformat()}: GitHub Repositories found:\n")
                f.write(f"{extraction}\n")
            
            print(f"📝 Extracted repositories: {extraction[:100]}...")
            return extraction
            
        except Exception as e:
            print(f"❌ Repository extraction failed: {e}")
            return "Repository extraction failed"
    
    def extract_soccer_info(self, screenshot_path: str) -> str:
        """Extract soccer post information"""
        with open(screenshot_path, "rb") as image_file:
            image_data = base64.b64encode(image_file.read()).decode('utf-8')
        
        prompt = """
        Analyze this Instagram screenshot for soccer/football content.
        Look for:
        - Posts about soccer/football
        - Images showing soccer fields, players, balls, goals
        - Captions mentioning soccer terms
        - Hashtags like #soccer #football #goal #fifa etc.
        
        If you find soccer content, describe it briefly.
        If no soccer content is visible, return "No soccer content found."
        """
        
        try:
            message = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=300,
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
                f.write(f"\n{datetime.now().isoformat()}: Instagram Soccer Content:\n")
                f.write(f"{extraction}\n")
            
            return extraction
            
        except Exception as e:
            print(f"❌ Soccer extraction failed: {e}")
            return "Soccer extraction failed"
    
    def run_navigation(self, objective: str, max_steps: int = 25):
        """Main navigation loop with Chrome and improved features"""
        
        print("🚀 Starting Chrome Hybrid AI Web Agent")
        print(f"🎯 Objective: {objective}")
        
        # Clear previous extraction file
        with open(self.extraction_file, "w") as f:
            f.write(f"Chrome Hybrid Agent Log - {datetime.now().isoformat()}\n")
            f.write(f"Objective: {objective}\n")
            f.write("="*60 + "\n\n")
        
        step = 0
        github_completed = False
        instagram_started = False
        soccer_found = False
        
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
                if not github_completed:
                    self.navigate_to_url_chrome("https://github.com/stars")
                elif not soccer_found:
                    self.navigate_to_url_chrome("https://instagram.com")
                self.coordinate_repeat_count = 0
                self.last_coordinates = None
                continue
            
            # Execute the recommended action
            action = analysis.get("action", "click")
            target = analysis.get("target", {})
            page_type = analysis.get("page_type", "")
            
            # Check for soccer detection
            if analysis.get("soccer_detected") or action == "soccer_found":
                print("⚽ SOCCER CONTENT FOUND!")
                self.extract_soccer_info(screenshot_path)
                soccer_found = True
                print("✅ Task completed successfully!")
                break
            
            if action == "navigate_url":
                url = target.get("url", "https://github.com/stars" if not github_completed else "https://instagram.com")
                success = self.navigate_to_url_chrome(url)
                
            elif action == "scroll":
                success = self.scroll_page()
                if "instagram" in page_type:
                    self.instagram_scroll_count += 1
                    if self.instagram_scroll_count >= self.max_instagram_scrolls:
                        print(f"⏰ Instagram scroll timeout ({self.max_instagram_scrolls} scrolls)")
                        print("📝 No soccer content found after extensive scrolling")
                        break
                
            elif action == "click":
                coords = target.get("coordinates", [100, 100])
                description = target.get("description", "Unknown element")
                success = self.click_coordinates(coords[0], coords[1], description)
                
            else:
                print(f"❓ Unknown action: {action}")
                success = False
            
            if not success:
                print("❌ Action failed, trying alternative...")
                if not github_completed:
                    self.navigate_to_url_chrome("https://github.com/stars")
                elif not soccer_found:
                    self.navigate_to_url_chrome("https://instagram.com")
            
            # Check for success indicators
            if "starred" in page_type or "stars" in page_type.lower():
                if not github_completed:
                    print("🎉 Found GitHub starred repositories page!")
                    self.extract_repository_info(screenshot_path)
                    github_completed = True
                    
                    print("🎯 Moving to Instagram part...")
                    time.sleep(2)
                    self.navigate_to_url_chrome("https://instagram.com")
                    
            elif "instagram" in page_type and not instagram_started:
                print("🎉 Reached Instagram! Starting soccer search...")
                instagram_started = True
                
            time.sleep(2)  # Brief pause between steps
        
        # Final summary
        print(f"\n{'='*50}")
        print("📋 FINAL SUMMARY:")
        print(f"✅ GitHub repositories: {'Completed' if github_completed else 'Not completed'}")
        print(f"⚽ Soccer content: {'Found!' if soccer_found else 'Not found'}")
        print(f"📄 Results saved to: {self.extraction_file}")
        print(f"🔢 Total steps taken: {step}")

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
    
    agent = ChromeHybridAgent()
    agent.run_navigation(objective.strip(), max_steps=30)

if __name__ == "__main__":
    main()
