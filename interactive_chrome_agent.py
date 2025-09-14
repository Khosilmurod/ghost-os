#!/usr/bin/env python3
"""
Interactive Chrome Agent - Actually clicks, scrolls, and interacts with pages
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

class InteractiveChromeAgent:
    def __init__(self):
        self.client = Anthropic()
        self.screenshots_dir = Path("screenshots")
        self.screenshots_dir.mkdir(exist_ok=True)
        self.extraction_file = "interactive_extraction.txt"
        self.github_repos_clicked = set()  # Track which repos we've visited
        self.instagram_scroll_count = 0
        self.max_instagram_scrolls = 10
        
    def take_screenshot(self) -> str:
        """Take screenshot and return path"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
        screenshot_path = self.screenshots_dir / f"screen_{timestamp}.png"
        
        subprocess.run([
            "screencapture", "-x", str(screenshot_path)
        ])
        
        print(f"📸 Screenshot: {screenshot_path}")
        return str(screenshot_path)
    
    def activate_chrome(self):
        """Ensure Chrome is the active application"""
        try:
            subprocess.run([
                'osascript', '-e', 
                'tell application "Google Chrome" to activate'
            ], check=True, capture_output=True)
            time.sleep(0.5)
        except subprocess.CalledProcessError:
            print("❌ Failed to activate Chrome")
    
    def navigate_to_url(self, url: str) -> bool:
        """Navigate to URL in Chrome"""
        try:
            print(f"🌐 Navigating to: {url}")
            self.activate_chrome()
            
            # Use Cmd+L to focus address bar
            subprocess.run([
                'osascript', '-e', 
                'tell application "System Events" to keystroke "l" using command down'
            ], check=True)
            time.sleep(0.5)
            
            # Clear and type URL
            subprocess.run([
                'osascript', '-e', 
                'tell application "System Events" to keystroke "a" using command down'
            ], check=True)
            time.sleep(0.2)
            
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
            
            time.sleep(3)  # Wait for page load
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Navigation failed: {e}")
            return False
    
    def click_at_coordinates(self, x: int, y: int, description: str = "") -> bool:
        """Click at specific coordinates"""
        try:
            self.activate_chrome()
            
            script = f'tell application "System Events" to click at {{{x}, {y}}}'
            result = subprocess.run(['osascript', '-e', script], 
                                  check=True, capture_output=True, text=True)
            
            print(f"🖱️ Clicked at ({x}, {y}) - {description}")
            time.sleep(2)  # Wait for page response
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Click failed at ({x}, {y}): {e}")
            return False
    
    def scroll_page(self, direction="down", amount=3) -> bool:
        """Scroll the page"""
        try:
            self.activate_chrome()
            
            if direction == "down":
                # Use Page Down key multiple times
                for _ in range(amount):
                    subprocess.run([
                        'osascript', '-e', 
                        'tell application "System Events" to key code 121'  # Page Down
                    ], check=True)
                    time.sleep(0.5)
                    
                print(f"📜 Scrolled down {amount} times")
                
            elif direction == "up":
                # Use Page Up key
                for _ in range(amount):
                    subprocess.run([
                        'osascript', '-e', 
                        'tell application "System Events" to key code 116'  # Page Up
                    ], check=True)
                    time.sleep(0.5)
                    
                print(f"📜 Scrolled up {amount} times")
            
            time.sleep(2)  # Wait for content to load
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Scroll failed: {e}")
            return False
    
    def analyze_page_with_ai(self, screenshot_path: str, task: str, retries: int = 2) -> dict:
        """Analyze page with robust error handling and fallback logic"""
        for attempt in range(retries + 1):
            try:
                with open(screenshot_path, "rb") as image_file:
                    image_data = base64.b64encode(image_file.read()).decode('utf-8')
                
                prompt = f"""
                Analyze this Chrome browser screenshot for the task: {task}
                
                Return ONLY valid JSON in this exact format:
                {{
                    "page_type": "github_stars|github_repo|instagram_feed|instagram_login|other",
                    "action_needed": "click_repo|scroll_instagram|extract_data|login|none|click_download|click_code",
                    "clickable_elements": [
                        {{"x": 100, "y": 200, "description": "repository name", "type": "repo_link"}},
                        {{"x": 300, "y": 400, "description": "scroll area", "type": "scroll_zone"}},
                        {{"x": 500, "y": 150, "description": "Download ZIP button", "type": "download_zip"}},
                        {{"x": 520, "y": 180, "description": "Code button", "type": "code_button"}}
                    ],
                    "content_found": "description of relevant content",
                    "soccer_detected": false,
                    "next_step": "what to do next"
                }}
                
                For GitHub: Find repository links to click, then find and click the 'Download ZIP' or 'Code' button inside the repo page.
                For Instagram: Look for soccer content or scroll areas.
                
                Be precise with coordinates and descriptions.
                """
                
                message = self.client.messages.create(
                    model="claude-3-5-sonnet-20241022",
                    max_tokens=800,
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
                # Remove trailing commas and fix common JSON issues
                response_text = response_text.replace(",\n}", "\n}").replace(",\n]", "\n]")
                # Try to parse JSON
                try:
                    response = json.loads(response_text.strip())
                    return response
                except json.JSONDecodeError as e:
                    print(f"⚠️ JSON parsing error (attempt {attempt+1}): {e}")
                    print(f"Raw response: {response_text[:200]}...")
                    if attempt < retries:
                        print("🔄 Retrying AI analysis with simpler prompt...")
                        # Use a simpler prompt for retry
                        task = "find clickable elements for download or code button" if "github" in task.lower() else "find scroll area"
                        continue
                    else:
                        # Fallback to hardcoded coordinates for common actions
                        if "github" in task.lower():
                            return {
                                "page_type": "github_repo",
                                "action_needed": "click_download",
                                "clickable_elements": [{"x": 520, "y": 180, "description": "Code button (fallback)", "type": "code_button"}],
                                "content_found": "Fallback to code button",
                                "soccer_detected": False,
                                "next_step": "Try clicking code/download button"
                            }
                        elif "instagram" in task.lower():
                            return {
                                "page_type": "instagram_feed",
                                "action_needed": "scroll_instagram",
                                "clickable_elements": [{"x": 700, "y": 400, "description": "fallback scroll area", "type": "general"}],
                                "content_found": "Fallback scroll",
                                "soccer_detected": False,
                                "next_step": "Try manual scroll"
                            }
            except Exception as e:
                print(f"❌ AI analysis failed: {e}")
                if attempt < retries:
                    continue
                return {
                    "page_type": "error",
                    "action_needed": "retry",
                    "clickable_elements": [],
                    "content_found": f"Analysis error: {e}",
                    "soccer_detected": False,
                    "next_step": "Try fallback action"
                }
        # Final fallback if all attempts fail
        return {
            "page_type": "error",
            "action_needed": "retry",
            "clickable_elements": [],
            "content_found": "No valid response from AI after retries.",
            "soccer_detected": False,
            "next_step": "Try fallback action"
        }
    
    def extract_github_repositories(self, screenshot_path: str) -> list:
        """Extract repository information from GitHub page"""
        try:
            with open(screenshot_path, "rb") as image_file:
                image_data = base64.b64encode(image_file.read()).decode('utf-8')
            
            prompt = """
            Extract ALL visible GitHub repository names from this screenshot.
            Look for links in the format "owner/repository-name" or repository titles.
            
            Return ONLY a simple JSON list like:
            ["owner/repo1", "owner/repo2", "owner/repo3"]
            
            If you see repository links with coordinates, include them all.
            """
            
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
            
            response_text = ""
            for content_block in message.content:
                if hasattr(content_block, 'text') and content_block.type == 'text':
                    response_text += content_block.text
            
            # Clean and parse
            response_text = response_text.strip()
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            
            repos = json.loads(response_text.strip())
            return repos if isinstance(repos, list) else []
            
        except Exception as e:
            print(f"❌ Repository extraction failed: {e}")
            return []
    
    def check_for_soccer_content(self, screenshot_path: str) -> dict:
        """Check if Instagram page contains soccer content"""
        try:
            with open(screenshot_path, "rb") as image_file:
                image_data = base64.b64encode(image_file.read()).decode('utf-8')
            
            prompt = """
            Analyze this Instagram screenshot for soccer/football content.
            Look for:
            - Soccer/football images (players, balls, fields, goals)
            - Soccer-related captions or text
            - Football hashtags (#soccer, #football, #goal, #fifa, etc.)
            - Sports-related posts
            
            Return JSON:
            {
                "soccer_found": true/false,
                "description": "what soccer content was found",
                "confidence": 0.9
            }
            """
            
            message = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=200,
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": image_data}}
                    ]
                }]
            )
            
            response_text = ""
            for content_block in message.content:
                if hasattr(content_block, 'text') and content_block.type == 'text':
                    response_text += content_block.text
            
            # Clean and parse
            response_text = response_text.strip()
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            
            result = json.loads(response_text.strip())
            return result
            
        except Exception as e:
            print(f"❌ Soccer detection failed: {e}")
            return {"soccer_found": False, "description": "Detection failed", "confidence": 0.0}
    
    def save_data(self, data_type: str, content: str):
        """Save extracted data to file"""
        timestamp = datetime.now().isoformat()
        with open(self.extraction_file, "a") as f:
            f.write(f"\n{timestamp} - {data_type}:\n{content}\n")
            f.write("-" * 50 + "\n")
    
    def run_github_task(self):
        """Complete GitHub starred repositories task"""
        print("🎯 Starting GitHub task...")
        
        # Navigate to GitHub stars
        if not self.navigate_to_url("https://github.com/stars"):
            return False
        
        time.sleep(3)
        screenshot = self.take_screenshot()
        
        # Extract repositories from main page
        repos = self.extract_github_repositories(screenshot)
        print(f"📋 Found {len(repos)} repositories on main page:")
        for repo in repos:
            print(f"  - {repo}")
        
        self.save_data("GitHub Repositories (Main Page)", "\n".join(repos))
        
        # Analyze page for clickable repository links
        analysis = self.analyze_page_with_ai(screenshot, "find repository links to click for more details")
        
        if analysis.get("action_needed") == "click_repo":
            clickable_repos = [elem for elem in analysis.get("clickable_elements", []) 
                             if elem.get("type") == "repo_link"]
            
            for repo_elem in clickable_repos[:3]:  # Click first 3 repos
                repo_desc = repo_elem.get("description", "")
                if repo_desc not in self.github_repos_clicked:
                    print(f"🔍 Clicking into repository: {repo_desc}")
                    
                    success = self.click_at_coordinates(
                        repo_elem.get("x", 400), 
                        repo_elem.get("y", 300),
                        f"Repository: {repo_desc}"
                    )
                    
                    if success:
                        time.sleep(3)  # Wait for repo page to load
                        repo_screenshot = self.take_screenshot()
                        
                        # Extract detailed info from repository page
                        detailed_repos = self.extract_github_repositories(repo_screenshot)
                        if detailed_repos:
                            self.save_data(f"Repository Details - {repo_desc}", 
                                         f"URL: Current page\nDetails: {detailed_repos}")
                        
                        self.github_repos_clicked.add(repo_desc)
                        
                        # Go back to stars page
                        subprocess.run([
                            'osascript', '-e', 
                            'tell application "System Events" to keystroke "["  using command down'  # Back
                        ], check=True)
                        time.sleep(2)
        
        print("✅ GitHub task completed!")
        return True
    
    def run_instagram_task(self):
        """Complete Instagram soccer search task"""
        print("🎯 Starting Instagram task...")
        
        # Navigate to Instagram
        if not self.navigate_to_url("https://instagram.com"):
            return False
        
        time.sleep(5)  # Wait for Instagram to load
        
        # Check if we need to login
        screenshot = self.take_screenshot()
        analysis = self.analyze_page_with_ai(screenshot, "check Instagram login status")
        
        if analysis.get("page_type") == "instagram_login":
            print("⚠️ Instagram requires login - continuing with available content")
            # You could add login logic here if needed
        
        # Start scrolling and searching for soccer content
        for scroll_count in range(self.max_instagram_scrolls):
            print(f"📜 Instagram scroll {scroll_count + 1}/{self.max_instagram_scrolls}")
            
            screenshot = self.take_screenshot()
            soccer_check = self.check_for_soccer_content(screenshot)
            
            if soccer_check.get("soccer_found", False):
                print(f"⚽ SOCCER CONTENT FOUND! {soccer_check.get('description', '')}")
                self.save_data("Instagram Soccer Content", 
                             f"Found: {soccer_check.get('description', 'Soccer post detected')}\n"
                             f"Confidence: {soccer_check.get('confidence', 'Unknown')}")
                return True
            
            # Scroll down to see more content
            if not self.scroll_page("down", 2):
                print("❌ Failed to scroll")
                break
            
            self.instagram_scroll_count += 1
            time.sleep(3)  # Wait for content to load
        
        print(f"⏰ Instagram search completed after {self.instagram_scroll_count} scrolls")
        print("📝 No soccer content found in visible posts")
        self.save_data("Instagram Search Result", f"No soccer content found after {self.instagram_scroll_count} scrolls")
        return False
    
    def run_full_task(self):
        """Run both GitHub and Instagram tasks"""
        print("🚀 Starting Interactive Chrome Agent")
        print("📝 Objective: Extract GitHub repos + Find Instagram soccer posts")
        
        # Initialize extraction file
        with open(self.extraction_file, "w") as f:
            f.write(f"Interactive Chrome Agent - {datetime.now().isoformat()}\n")
            f.write("=" * 60 + "\n\n")
        
        # Task 1: GitHub repositories
        github_success = self.run_github_task()
        
        time.sleep(2)  # Brief pause between tasks
        
        # Task 2: Instagram soccer search
        instagram_success = self.run_instagram_task()
        
        # Final summary
        print("\n" + "=" * 50)
        print("📋 FINAL RESULTS:")
        print(f"✅ GitHub repositories: {'Success' if github_success else 'Failed'}")
        print(f"⚽ Instagram soccer: {'Found!' if instagram_success else 'Not found'}")
        print(f"📄 Results saved to: {self.extraction_file}")
        
        return github_success and instagram_success

def main():
    """Main function"""
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("❌ ANTHROPIC_API_KEY not found")
        return
    
    agent = InteractiveChromeAgent()
    agent.run_full_task()

if __name__ == "__main__":
    main()
