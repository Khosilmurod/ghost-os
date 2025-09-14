#!/usr/bin/env python3
"""
Interactive Command Agent - User can input custom commands for the agent to execute
"""

import time
import subprocess
import os
import base64
import json
from anthropic import Anthropic
from PIL import Image
import io
from dotenv import load_dotenv

class InteractiveCommandAgent:
    def __init__(self):
        # Load environment variables from .env file
        load_dotenv()
        
        api_key = os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not found in environment variables. Please check your .env file.")
        
        print(f"🔑 API Key loaded: {api_key[:10]}...{api_key[-10:]}")
        self.client = Anthropic(api_key=api_key)
        
        # Track collected data
        self.collected_posts = []
        self.target_posts = 10
        print("🤖 Interactive Command Agent initialized!")
        print("📝 You can give me any web automation task and I'll execute it.")
        print("💡 Examples:")
        print("   - 'Go to GitHub and find my starred repos'")
        print("   - 'Navigate to Instagram and find soccer posts'")
        print("   - 'Go to YouTube and search for music videos'")
        print("   - 'Visit Reddit and find programming posts'")
        print("🛑 Type 'quit' or 'exit' to stop the agent\n")

    def take_screenshot(self) -> str:
        """Take a screenshot of the current screen"""
        screenshot_path = "/tmp/agent_screenshot.png"
        subprocess.run([
            "screencapture", "-x", screenshot_path
        ], check=True)
        return screenshot_path

    def open_chrome(self):
        """Open Chrome browser"""
        try:
            subprocess.run([
                "osascript", "-e", 
                'tell application "Google Chrome" to activate'
            ], check=True)
            time.sleep(0.2)
        except subprocess.CalledProcessError:
            print("⚠️ Chrome not found, trying to open...")
            subprocess.run(["open", "-a", "Google Chrome"], check=True)
            time.sleep(0.2)

    def navigate_to_url(self, url: str):
        """Navigate to a specific URL"""
        subprocess.run([
            "osascript", "-e", 
            f'''
            tell application "Google Chrome"
                activate
                tell front window to set URL of active tab to "{url}"
            end tell
            '''
        ], check=True)
    time.sleep(0.2)

    def click_at_coordinates(self, x: int, y: int):
        """Click at specific coordinates"""
        subprocess.run([
            "osascript", "-e",
            f'''
            tell application "System Events"
                click at {{{x}, {y}}}
            end tell
            '''
        ], check=True)
    time.sleep(0.2)

    def scroll_page(self, direction="down", amount=5):
        """Scroll the page quickly"""
        key_code = "116" if direction == "up" else "125"  # up arrow : down arrow
        for _ in range(15):
            subprocess.run([
                "osascript", "-e",
                f'''
                tell application "System Events"
                    key code {key_code}
                end tell
                '''
            ], check=True)
            time.sleep(0.1)

    def type_text(self, text: str):
        """Type text at current cursor position"""
        subprocess.run([
            "osascript", "-e",
            f'''
            tell application "System Events"
                keystroke "{text}"
            end tell
            '''
        ], check=True)
    time.sleep(0.2)

    def press_key(self, key: str):
        """Press a specific key (return, tab, etc.)"""
        subprocess.run([
            "osascript", "-e",
            f'''
            tell application "System Events"
                key code {key}
            end tell
            '''
        ], check=True)
    time.sleep(0.2)

    def analyze_screenshot_with_ai(self, screenshot_path: str, user_command: str) -> dict:
        """Analyze screenshot and determine next action based on user command"""
        try:
            with open(screenshot_path, "rb") as image_file:
                image_data = base64.b64encode(image_file.read()).decode('utf-8')
            
            prompt = f"""
            User Command: "{user_command}"
            
            Analyze this screenshot and determine what action to take to fulfill the user's command.
            
            CRITICAL: Return ONLY clean JSON without any control characters, newlines in strings, or formatting issues.
            
            JSON Format:
            {{
                "current_page": "brief page description",
                "user_intent": "user goal",
                "action_needed": "navigate_url|click_element|scroll|type_text|search|extract_data|complete",
                "action_details": {{
                    "url": "URL if navigate_url",
                    "coordinates": {{"x": 0, "y": 0}},
                    "text_to_type": "text if type_text",
                    "scroll_direction": "up|down",
                    "content": "post summaries if extract_data",
                    "filename": "summary.txt",
                    "description": "action description"
                }},
                "reasoning": "brief reasoning",
                "next_steps": "next action",
                "posts_visible": ["Post 1 summary", "Post 2 summary"],
                "posts_count": 0
            }}
            
            RULES:
            - Keep all text simple and clean
            - No special characters or newlines in strings
            - If Instagram: scroll to see more posts or extract_data when 10+ visible
            - For posts: include username and brief content description
            - Use exact coordinates for clickable elements
            """
            
            message = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1200,
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": image_data}}
                    ]
                }]
            )
            
            # Parse response
            response_text = ""
            for content_block in message.content:
                if hasattr(content_block, 'text') and content_block.type == 'text':
                    response_text += content_block.text
            
            # Clean response
            response_text = response_text.strip()
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]
            
            # Remove control characters and fix JSON issues
            import re
            response_text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', response_text)  # Remove control characters
            response_text = response_text.replace(",\n}", "\n}").replace(",\n]", "\n]")
            response_text = response_text.replace('\n', ' ').replace('\r', ' ')  # Replace newlines
            # Fix double quotes in strings
            response_text = re.sub(r'(?<!\\)"([^"]*)"(?=[,}\]])', r'"\1"', response_text)
            
            # Remove control characters that cause JSON parsing errors
            import re
            response_text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', response_text)
            
            try:
                response = json.loads(response_text.strip())
                return response
            except json.JSONDecodeError as e:
                print(f"⚠️ JSON parsing error: {e}")
                print(f"Raw response (first 200 chars): {response_text[:200]}")
                
                # Try to extract basic info for Instagram
                if "instagram" in user_command.lower():
                    return {
                        "current_page": "Instagram feed",
                        "user_intent": user_command,
                        "action_needed": "scroll",
                        "action_details": {"scroll_direction": "down", "description": "scroll to load more posts"},
                        "reasoning": "JSON parsing failed, trying to scroll Instagram",
                        "next_steps": "Continue scrolling to find posts",
                        "posts_visible": [],
                        "posts_count": 0
                    }
                else:
                    return {
                        "current_page": "Unknown page",
                        "user_intent": user_command,
                        "action_needed": "navigate_url",
                        "action_details": {"url": "https://www.google.com", "description": "fallback to Google"},
                        "reasoning": "JSON parsing failed, using fallback",
                        "next_steps": "Try again with valid page"
                    }
                
        except Exception as e:
            print(f"❌ AI analysis failed: {e}")
            return {
                "current_page": "Error analyzing page",
                "user_intent": user_command,
                "action_needed": "navigate_url",
                "action_details": {"url": "https://www.google.com", "description": "fallback due to error"},
                "reasoning": f"Analysis error: {e}",
                "next_steps": "Try again"
            }

    def save_to_file(self, content: str, filename: str = "summary.txt") -> bool:
        """Save content to a file on the desktop"""
        try:
            desktop_path = os.path.expanduser("~/Desktop")
            file_path = os.path.join(desktop_path, filename)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"💾 Saved content to: {file_path}")
            return True
        except Exception as e:
            print(f"❌ Failed to save file: {e}")
            return False

    def execute_action(self, action_data: dict) -> bool:
        """Execute the determined action"""
        action = action_data.get("action_needed")
        details = action_data.get("action_details", {})
        
        print(f"🎯 Action: {action}")
        print(f"💭 Reasoning: {action_data.get('reasoning', 'No reasoning provided')}")
        
        try:
            if action == "navigate_url":
                url = details.get("url")
                if url:
                    print(f"🌐 Navigating to: {url}")
                    self.navigate_to_url(url)
                    return True
                    
            elif action == "click_element":
                coords = details.get("coordinates", {})
                x, y = coords.get("x", 0), coords.get("y", 0)
                if x > 0 and y > 0:
                    print(f"👆 Clicking at ({x}, {y}): {details.get('description', '')}")
                    self.click_at_coordinates(x, y)
                    return True
                    
            elif action == "scroll":
                direction = details.get("scroll_direction", "down")
                print(f"📜 Scrolling {direction}")
                self.scroll_page(direction)
                return True
                
            elif action == "type_text":
                text = details.get("text_to_type", "")
                if text:
                    print(f"⌨️ Typing: {text}")
                    self.type_text(text)
                    return True
                    
            elif action == "search":
                # Usually involves clicking search box and typing
                coords = details.get("coordinates", {})
                text = details.get("text_to_type", "")
                x, y = coords.get("x", 0), coords.get("y", 0)
                
                if x > 0 and y > 0:
                    print(f"🔍 Clicking search box at ({x}, {y})")
                    self.click_at_coordinates(x, y)
                    time.sleep(1)
                
                if text:
                    print(f"🔍 Searching for: {text}")
                    self.type_text(text)
                    self.press_key("36")  # Return key
                    return True
            
            elif action == "extract_data":
                # Extract data from current page and save to file
                content = details.get("content", "")
                filename = details.get("filename", "summary.txt")
                
                if content:
                    print(f"📝 Extracting and saving data...")
                    return self.save_to_file(content, filename)
                else:
                    print("⚠️ No content to extract")
                    return False
                    
            elif action == "complete":
                print("✅ Task completed!")
                return True
                
            else:
                print(f"⚠️ Unknown action: {action}")
                return False
                
        except Exception as e:
            print(f"❌ Action execution failed: {e}")
            return False
            
        return False

    def run_command(self, user_command: str):
        """Execute a user command"""
        print(f"\n🚀 Executing command: '{user_command}'")
        print("="*50)
        
        # Open Chrome if not already open
        self.open_chrome()
        
        # If user mentions specific sites, navigate there first
        if "instagram" in user_command.lower() or "insta" in user_command.lower():
            print("🌐 Navigating to Instagram...")
            self.navigate_to_url("https://www.instagram.com")
        elif "github" in user_command.lower():
            print("🌐 Navigating to GitHub...")
            self.navigate_to_url("https://github.com")
        elif "youtube" in user_command.lower():
            print("🌐 Navigating to YouTube...")
            self.navigate_to_url("https://www.youtube.com")
        elif "reddit" in user_command.lower():
            print("🌐 Navigating to Reddit...")
            self.navigate_to_url("https://www.reddit.com")
        
        max_steps = 15
        step = 0
        
        # Reset collected data for new command
        self.collected_posts = []
        if "10 posts" in user_command.lower():
            self.target_posts = 10
        elif "5 posts" in user_command.lower():
            self.target_posts = 5
        else:
            self.target_posts = 10
        
        while step < max_steps:
            step += 1
            print(f"\n📸 Step {step}: Taking screenshot and analyzing...")
            print(f"📊 Posts collected so far: {len(self.collected_posts)}/{self.target_posts}")
            
            # Take screenshot
            screenshot_path = self.take_screenshot()
            
            # Analyze with AI
            action_data = self.analyze_screenshot_with_ai(screenshot_path, user_command)
            
            print(f"🔍 Current page: {action_data.get('current_page', 'Unknown')}")
            
            # Collect posts if visible
            posts_visible = action_data.get("posts_visible", [])
            if posts_visible and isinstance(posts_visible, list):
                for post in posts_visible:
                    if isinstance(post, str) and post not in self.collected_posts and len(self.collected_posts) < self.target_posts:
                        self.collected_posts.append(post)
                        post_preview = post[:50] if len(post) > 50 else post
                        print(f"📝 Added post: {post_preview}...")
            
            # Check if we have enough posts
            if len(self.collected_posts) >= self.target_posts and "instagram" in user_command.lower():
                print(f"🎯 Collected {len(self.collected_posts)} posts! Saving to file...")
                content = f"Instagram Posts Summary ({len(self.collected_posts)} posts):\n\n"
                for i, post in enumerate(self.collected_posts[:self.target_posts], 1):
                    content += f"{i}. {post}\n\n"
                
                self.save_to_file(content, "summary.txt")
                print("🎉 Task completed successfully!")
                break
            
            # Check if task is complete
            if action_data.get("action_needed") == "complete":
                print("🎉 Task completed successfully!")
                break
            
            # Execute action
            success = self.execute_action(action_data)
            
            if not success:
                print("⚠️ Action failed, trying next step...")
            
            # Wait before next step
            time.sleep(0.5)
            
            # Check if we should continue
            next_steps = action_data.get("next_steps", "")
            if "stop" in next_steps.lower() or "complete" in next_steps.lower():
                print("✅ Task appears to be complete!")
                break
        
        if step >= max_steps:
            print(f"⏰ Reached maximum steps ({max_steps}). Task may be incomplete.")
        
        print("\n" + "="*50)
        print("Command execution finished!")

    def run(self):
        """Main interactive loop"""
        while True:
            try:
                # Get user input
                user_input = input("\n🤖 What would you like me to do? (or 'quit' to exit): ").strip()
                
                # Check for exit commands
                if user_input.lower() in ['quit', 'exit', 'q', 'stop']:
                    print("👋 Goodbye! Agent shutting down.")
                    break
                
                # Check for empty input
                if not user_input:
                    print("⚠️ Please enter a command.")
                    continue
                
                # Execute the command
                self.run_command(user_input)
                
            except KeyboardInterrupt:
                print("\n\n🛑 Agent interrupted by user.")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
                continue

if __name__ == "__main__":
    agent = InteractiveCommandAgent()
    agent.run()
