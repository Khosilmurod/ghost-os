#!/usr/bin/env python3
"""
Intelligent Web Navigation Agent
Analyzes pages, understands structure, makes decisions, and navigates thoughtfully
"""

import asyncio
import time
import subprocess
import logging
import os
import re
import json
from PIL import Image
import pytesseract
import cv2
import numpy as np
from typing import List, Optional, Tuple, Dict, Any
from anthropic import Anthropic

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

class IntelligentWebAgent:
    """
    Intelligent web agent that thinks, analyzes, and navigates like a human
    Uses vision + AI reasoning to understand page structure and make navigation decisions
    """
    
    def __init__(self):
        self.screenshot_dir = "/Users/khosilmurod/Desktop/web_screenshots"
        os.makedirs(self.screenshot_dir, exist_ok=True)
        self.step_counter = 0
        self.navigation_history = []
        self.page_analysis_cache = {}
        
        # Initialize Anthropic client
        api_key = os.getenv('ANTHROPIC_API_KEY', '')
        if api_key:
            self.client = Anthropic(api_key=api_key)
            self.ai_enabled = True
            logger.info("🧠 Intelligent Web Agent initialized with AI")
        else:
            self.client = None
            self.ai_enabled = False
            logger.info("🧠 Intelligent Web Agent initialized (AI disabled - no API key)")
    
    def take_screenshot(self, name="step") -> str:
        """Take screenshot and return path"""
        self.step_counter += 1
        screenshot_path = f"{self.screenshot_dir}/{name}_{self.step_counter:03d}.png"
        
        result = subprocess.run([
            "screencapture", "-x", screenshot_path
        ], capture_output=True)
        
        if result.returncode == 0:
            logger.info(f"📸 Screenshot saved: {os.path.basename(screenshot_path)}")
            return screenshot_path
        else:
            logger.error("❌ Screenshot failed")
            return ""
    
    def analyze_page_structure(self, screenshot_path: str) -> Dict[str, Any]:
        """Analyze the page structure using OCR and AI reasoning"""
        if not screenshot_path or not os.path.exists(screenshot_path):
            return {}
        
        try:
            # Extract text with positions
            img = Image.open(screenshot_path)
            img_np = np.array(img)
            gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
            
            # Get detailed OCR data
            data = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DICT)
            
            # Organize text elements by position
            elements = []
            for i, text in enumerate(data['text']):
                if text.strip() and data['conf'][i] > 30:
                    elements.append({
                        'text': text.strip(),
                        'x': data['left'][i],
                        'y': data['top'][i],
                        'width': data['width'][i],
                        'height': data['height'][i],
                        'confidence': data['conf'][i]
                    })
            
            # Get full text for AI analysis
            full_text = pytesseract.image_to_string(gray)
            
            # Analyze with AI
            analysis = self.ai_analyze_page(full_text, elements)
            
            # Combine OCR data with AI analysis
            result = {
                'elements': elements,
                'full_text': full_text,
                'ai_analysis': analysis,
                'clickable_items': self.identify_clickable_items(elements),
                'navigation_options': self.find_navigation_options(elements),
                'data_sections': self.identify_data_sections(elements)
            }
            
            logger.info(f"🔍 Page analysis complete: {len(elements)} elements found")
            return result
            
        except Exception as e:
            logger.error(f"❌ Page analysis failed: {e}")
            return {}
    
    def ai_analyze_page(self, full_text: str, elements: List[Dict]) -> Dict[str, Any]:
        """Use AI to analyze page content and structure"""
        try:
            # Extract key information for AI analysis
            element_summary = []
            for elem in elements[:50]:  # Limit to avoid token overflow
                element_summary.append(f"'{elem['text']}' at ({elem['x']}, {elem['y']})")
            
            prompt = f"""
            Analyze this web page content and structure:
            
            FULL TEXT:
            {full_text[:2000]}  
            
            KEY ELEMENTS:
            {chr(10).join(element_summary[:30])}
            
            Please analyze and return JSON with:
            1. page_type: What type of page is this? (login, profile, repository_list, home, etc.)
            2. main_content: What is the main content/purpose of this page?
            3. navigation_elements: List of navigation links/buttons you can identify
            4. data_elements: List of data items (like repository names, user info, etc.)
            5. next_actions: What actions would make sense to take next?
            6. requires_login: Does this page require login to access full functionality?
            7. pagination: Are there pagination controls visible?
            
            Return ONLY valid JSON, no other text.
            """
            
            response = self.client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=1000,
                messages=[{
                    "role": "user", 
                    "content": prompt
                }]
            )
            
            # Parse AI response
            ai_text = response.content[0].text.strip()
            
            # Clean up the response to extract JSON
            if ai_text.startswith('```json'):
                ai_text = ai_text[7:-3]
            elif ai_text.startswith('```'):
                ai_text = ai_text[3:-3]
            
            return json.loads(ai_text)
            
        except Exception as e:
            logger.warning(f"⚠️ AI analysis failed: {e}")
            return {
                "page_type": "unknown",
                "main_content": "Unable to analyze",
                "navigation_elements": [],
                "data_elements": [],
                "next_actions": ["scroll", "look for clickable elements"],
                "requires_login": False,
                "pagination": False
            }
    
    def identify_clickable_items(self, elements: List[Dict]) -> List[Dict]:
        """Identify potentially clickable items"""
        clickable_keywords = [
            'button', 'click', 'link', 'sign', 'login', 'register', 'submit', 
            'repositories', 'profile', 'settings', 'new', 'create', 'edit',
            'view', 'more', 'next', 'previous', 'page', 'tab', 'menu'
        ]
        
        clickable = []
        for elem in elements:
            text_lower = elem['text'].lower()
            
            # Check if text contains clickable keywords
            if any(keyword in text_lower for keyword in clickable_keywords):
                clickable.append({
                    **elem,
                    'click_type': 'keyword_based',
                    'center_x': elem['x'] + elem['width'] // 2,
                    'center_y': elem['y'] + elem['height'] // 2
                })
            
            # Check for link-like patterns
            elif ('/' in elem['text'] or elem['text'].startswith('http') or 
                  elem['text'].endswith('.com')):
                clickable.append({
                    **elem,
                    'click_type': 'link_pattern',
                    'center_x': elem['x'] + elem['width'] // 2,
                    'center_y': elem['y'] + elem['height'] // 2
                })
        
        return clickable
    
    def find_navigation_options(self, elements: List[Dict]) -> List[Dict]:
        """Find navigation options on the page"""
        nav_keywords = [
            'home', 'about', 'contact', 'repositories', 'profile', 'settings',
            'dashboard', 'projects', 'issues', 'pull requests', 'wiki', 'security',
            'insights', 'marketplace', 'explore', 'notifications', 'help'
        ]
        
        navigation = []
        for elem in elements:
            text_lower = elem['text'].lower().strip()
            
            if text_lower in nav_keywords or any(nav in text_lower for nav in nav_keywords):
                navigation.append({
                    **elem,
                    'nav_type': text_lower,
                    'center_x': elem['x'] + elem['width'] // 2,
                    'center_y': elem['y'] + elem['height'] // 2
                })
        
        return navigation
    
    def identify_data_sections(self, elements: List[Dict]) -> List[Dict]:
        """Identify sections that contain data"""
        data_patterns = [
            r'^[\w\-\.]+/[\w\-\.]+$',  # repo format: user/repo
            r'^\d+\s+(stars?|forks?|watchers?)$',  # stats
            r'^Updated\s+\d+\s+(days?|months?|years?)\s+ago$',  # update info
            r'^\d+\s+(minutes?|hours?|days?)\s+ago$',  # time info
        ]
        
        data_sections = []
        for elem in elements:
            text = elem['text'].strip()
            
            for pattern in data_patterns:
                if re.match(pattern, text, re.IGNORECASE):
                    data_sections.append({
                        **elem,
                        'data_type': 'matched_pattern',
                        'pattern': pattern
                    })
                    break
            
            # Also check for potential repository names
            if ('/' in text and len(text.split('/')) == 2 and 
                len(text) < 100 and not any(char in text for char in ['@', 'http'])):
                data_sections.append({
                    **elem,
                    'data_type': 'repository_name'
                })
        
        return data_sections
    
    def make_intelligent_decision(self, analysis: Dict[str, Any], goal: str) -> Dict[str, Any]:
        """Make an intelligent decision about what action to take next"""
        try:
            # Prepare decision context
            context = {
                'page_type': analysis.get('ai_analysis', {}).get('page_type', 'unknown'),
                'navigation_options': len(analysis.get('navigation_options', [])),
                'clickable_items': len(analysis.get('clickable_items', [])),
                'data_sections': len(analysis.get('data_sections', [])),
                'goal': goal
            }
            
            prompt = f"""
            I need to make a decision about what action to take on this web page.
            
            CONTEXT:
            - Page Type: {context['page_type']}
            - Goal: {goal}
            - Navigation Options Available: {context['navigation_options']}
            - Clickable Items Found: {context['clickable_items']}
            - Data Sections Found: {context['data_sections']}
            
            AI ANALYSIS:
            {json.dumps(analysis.get('ai_analysis', {}), indent=2)}
            
            AVAILABLE ACTIONS:
            - click: Click on a specific element
            - scroll: Scroll the page (up/down)
            - type: Type text into a field
            - navigate: Go to a different URL
            - extract: Extract data from current page
            - wait: Wait for page to load/change
            
            Please decide the BEST next action to achieve the goal and return JSON with:
            1. action: The action to take (click/scroll/type/navigate/extract/wait)
            2. target: What to target (element text, direction, URL, etc.)
            3. reasoning: Why this action makes sense
            4. confidence: How confident you are (1-10)
            5. alternatives: Other possible actions if this fails
            
            Return ONLY valid JSON.
            """
            
            response = self.client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=800,
                messages=[{
                    "role": "user", 
                    "content": prompt
                }]
            )
            
            decision_text = response.content[0].text.strip()
            
            # Clean up the response
            if decision_text.startswith('```json'):
                decision_text = decision_text[7:-3]
            elif decision_text.startswith('```'):
                decision_text = decision_text[3:-3]
            
            decision = json.loads(decision_text)
            logger.info(f"🧠 AI Decision: {decision['action']} -> {decision['target']}")
            logger.info(f"💭 Reasoning: {decision['reasoning']}")
            
            return decision
            
        except Exception as e:
            logger.error(f"❌ Decision making failed: {e}")
            return {
                "action": "scroll",
                "target": "down",
                "reasoning": "Fallback action when AI decision fails",
                "confidence": 3,
                "alternatives": ["wait", "click on visible links"]
            }
    
    def execute_action(self, action: Dict[str, Any], analysis: Dict[str, Any]) -> bool:
        """Execute the decided action"""
        action_type = action.get('action', '').lower()
        target = action.get('target', '')
        
        try:
            if action_type == 'click':
                return self.intelligent_click(target, analysis)
            
            elif action_type == 'scroll':
                direction = target.lower() if target else 'down'
                return self.scroll(direction)
            
            elif action_type == 'type':
                return self.type_text(target)
            
            elif action_type == 'navigate':
                return self.navigate_to_url(target)
            
            elif action_type == 'extract':
                return self.extract_data(analysis)
            
            elif action_type == 'wait':
                wait_time = int(target) if target.isdigit() else 3
                logger.info(f"⏰ Waiting {wait_time} seconds...")
                time.sleep(wait_time)
                return True
            
            else:
                logger.warning(f"❓ Unknown action: {action_type}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Action execution failed: {e}")
            return False
    
    def intelligent_click(self, target: str, analysis: Dict[str, Any]) -> bool:
        """Intelligently find and click on the target"""
        elements = analysis.get('elements', [])
        clickable_items = analysis.get('clickable_items', [])
        navigation_options = analysis.get('navigation_options', [])
        
        # First try exact matches in clickable items
        for item in clickable_items:
            if target.lower() in item['text'].lower():
                return self.click_at(item['center_x'], item['center_y'])
        
        # Then try navigation options
        for nav in navigation_options:
            if target.lower() in nav['text'].lower():
                return self.click_at(nav['center_x'], nav['center_y'])
        
        # Finally try all elements
        for elem in elements:
            if target.lower() in elem['text'].lower():
                center_x = elem['x'] + elem['width'] // 2
                center_y = elem['y'] + elem['height'] // 2
                return self.click_at(center_x, center_y)
        
        logger.warning(f"❌ Could not find clickable target: {target}")
        return False
    
    def click_at(self, x: int, y: int) -> bool:
        """Click at specific coordinates"""
        script = f'''
        tell application "System Events"
            click at {{{x}, {y}}}
        end tell
        '''
        
        result = subprocess.run(["osascript", "-e", script], capture_output=True)
        if result.returncode == 0:
            logger.info(f"🖱️ Clicked at ({x}, {y})")
            return True
        return False
    
    def scroll(self, direction: str = "down", amount: int = 5) -> bool:
        """Scroll the page"""
        scroll_amount = -amount if direction == "down" else amount
        
        script = f'''
        tell application "System Events"
            scroll (first window of (first application process whose frontmost is true)) by {scroll_amount}
        end tell
        '''
        
        result = subprocess.run(["osascript", "-e", script], capture_output=True)
        if result.returncode == 0:
            logger.info(f"📜 Scrolled {direction}")
            return True
        return False
    
    def type_text(self, text: str) -> bool:
        """Type text"""
        escaped_text = text.replace('\\', '\\\\').replace('"', '\\"')
        
        script = f'''
        tell application "System Events"
            keystroke "{escaped_text}"
        end tell
        '''
        
        result = subprocess.run(["osascript", "-e", script], capture_output=True)
        if result.returncode == 0:
            logger.info(f"⌨️ Typed: {text}")
            return True
        return False
    
    def navigate_to_url(self, url: str) -> bool:
        """Navigate to a specific URL"""
        # Focus address bar and type URL
        script1 = '''
        tell application "System Events"
            keystroke "l" using {command down}
        end tell
        '''
        
        script2 = f'''
        tell application "System Events"
            keystroke "{url}"
            key code 36
        end tell
        '''
        
        result1 = subprocess.run(["osascript", "-e", script1], capture_output=True)
        time.sleep(0.5)
        result2 = subprocess.run(["osascript", "-e", script2], capture_output=True)
        
        if result1.returncode == 0 and result2.returncode == 0:
            logger.info(f"🌐 Navigated to: {url}")
            return True
        return False
    
    def extract_data(self, analysis: Dict[str, Any]) -> bool:
        """Extract data from the current page"""
        data_sections = analysis.get('data_sections', [])
        
        if not data_sections:
            logger.warning("❌ No data sections found to extract")
            return False
        
        # Extract repository names or other data
        extracted_data = []
        for section in data_sections:
            if section.get('data_type') == 'repository_name':
                extracted_data.append(section['text'])
        
        if extracted_data:
            self.save_extracted_data(extracted_data, "intelligent_extraction.txt")
            return True
        
        return False
    
    def save_extracted_data(self, data: List[str], filename: str) -> bool:
        """Save extracted data to file"""
        try:
            filepath = f"/Users/khosilmurod/Desktop/{filename}"
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("Intelligent Web Agent Extraction\n")
                f.write("=" * 35 + "\n\n")
                
                for i, item in enumerate(data, 1):
                    f.write(f"{i:3d}. {item}\n")
                
                f.write(f"\nTotal items: {len(data)}\n")
                f.write(f"Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            
            logger.info(f"💾 Saved {len(data)} items to {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to save data: {e}")
            return False
    
    async def intelligent_navigate(self, goal: str, max_steps: int = 10) -> bool:
        """
        Intelligently navigate and accomplish a goal
        This is the main method that thinks and acts like a human
        """
        logger.info(f"🎯 Starting intelligent navigation with goal: {goal}")
        
        for step in range(1, max_steps + 1):
            logger.info(f"\n🚀 STEP {step}/{max_steps}")
            logger.info("=" * 50)
            
            # Take screenshot and analyze current state
            screenshot = self.take_screenshot(f"analysis_step_{step}")
            if not screenshot:
                logger.error("❌ Could not capture screenshot")
                break
            
            # Analyze the current page
            logger.info("🔍 Analyzing current page structure...")
            analysis = self.analyze_page_structure(screenshot)
            
            if not analysis:
                logger.error("❌ Could not analyze page")
                break
            
            # Log what we found
            ai_analysis = analysis.get('ai_analysis', {})
            logger.info(f"📄 Page Type: {ai_analysis.get('page_type', 'unknown')}")
            logger.info(f"📋 Main Content: {ai_analysis.get('main_content', 'unknown')}")
            logger.info(f"🔗 Navigation Options: {len(analysis.get('navigation_options', []))}")
            logger.info(f"📊 Data Sections: {len(analysis.get('data_sections', []))}")
            
            # Make intelligent decision
            logger.info("🧠 Making intelligent decision...")
            decision = self.make_intelligent_decision(analysis, goal)
            
            logger.info(f"✨ Decision: {decision['action']} -> {decision['target']}")
            logger.info(f"🎯 Confidence: {decision['confidence']}/10")
            
            # Execute the decision
            logger.info("⚡ Executing action...")
            success = self.execute_action(decision, analysis)
            
            if success:
                logger.info("✅ Action executed successfully")
                
                # Wait for page to update
                time.sleep(2)
                
                # Check if we've achieved our goal
                if self.check_goal_completion(goal, analysis):
                    logger.info("🎉 Goal achieved!")
                    return True
                    
            else:
                logger.warning("⚠️ Action failed, trying alternatives...")
                
                # Try alternatives if available
                alternatives = decision.get('alternatives', [])
                for alt in alternatives[:2]:  # Try up to 2 alternatives
                    logger.info(f"🔄 Trying alternative: {alt}")
                    alt_action = {"action": alt, "target": ""}
                    if self.execute_action(alt_action, analysis):
                        logger.info("✅ Alternative action succeeded")
                        time.sleep(2)
                        break
            
            # Store navigation history
            self.navigation_history.append({
                'step': step,
                'analysis': ai_analysis,
                'decision': decision,
                'success': success
            })
        
        logger.warning(f"⚠️ Reached maximum steps ({max_steps}) without achieving goal")
        return False
    
    def check_goal_completion(self, goal: str, analysis: Dict[str, Any]) -> bool:
        """Check if the goal has been completed"""
        goal_lower = goal.lower()
        ai_analysis = analysis.get('ai_analysis', {})
        
        # Check for specific goal patterns
        if 'extract' in goal_lower and 'repo' in goal_lower:
            data_sections = analysis.get('data_sections', [])
            repo_sections = [d for d in data_sections if d.get('data_type') == 'repository_name']
            return len(repo_sections) > 0
        
        if 'login' in goal_lower:
            return 'profile' in ai_analysis.get('page_type', '').lower()
        
        if 'repositories' in goal_lower or 'repos' in goal_lower:
            page_type = ai_analysis.get('page_type', '').lower()
            return 'repository' in page_type or 'repo' in page_type
        
        return False

# Example usage functions
async def github_intelligent_extraction():
    """Demonstrate intelligent GitHub navigation"""
    agent = IntelligentWebAgent()
    
    print("🧠 Intelligent GitHub Repository Extraction")
    print("=" * 50)
    
    # Open Chrome first
    subprocess.run(["osascript", "-e", 'tell application "Google Chrome" to activate'], capture_output=True)
    time.sleep(3)
    
    # Navigate to GitHub and extract repositories intelligently
    goal = "Navigate to GitHub, find my repositories page, and extract all repository names"
    
    success = await agent.intelligent_navigate(goal, max_steps=8)
    
    if success:
        print("\n🎉 Mission accomplished!")
    else:
        print("\n⚠️ Mission incomplete, but learning achieved!")
    
    # Print navigation history
    print("\n📚 Navigation History:")
    print("-" * 30)
    for entry in agent.navigation_history:
        print(f"Step {entry['step']}: {entry['decision']['action']} -> {entry['decision']['target']}")
        print(f"  Success: {'✅' if entry['success'] else '❌'}")
        print(f"  Page: {entry['analysis'].get('page_type', 'unknown')}")
        print()

async def interactive_intelligent_mode():
    """Interactive mode with intelligent decision making"""
    agent = IntelligentWebAgent()
    
    print("🧠 Intelligent Web Agent - Interactive Mode")
    print("=" * 50)
    print("Describe your goal in natural language.")
    print("Examples:")
    print("  • 'Find and extract all my GitHub repositories'")
    print("  • 'Navigate to my profile settings'")
    print("  • 'Find repositories related to machine learning'")
    print("  • 'Login to GitHub and go to my starred repositories'")
    print()
    
    while True:
        try:
            goal = input("🎯 What would you like to accomplish? ").strip()
            
            if goal.lower() in ['quit', 'exit', 'q']:
                break
            
            if goal:
                print(f"\n🚀 Working on: {goal}")
                success = await agent.intelligent_navigate(goal)
                
                if success:
                    print("🎉 Goal accomplished!")
                else:
                    print("⚠️ Goal not fully achieved, but progress made!")
                
                print("\n" + "="*50 + "\n")
                
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

async def main():
    print("🧠 Intelligent Web Navigation Agent")
    print("Thinks, analyzes, and navigates like a human")
    print("=" * 60)
    
    print("Choose mode:")
    print("1. Intelligent GitHub extraction demo")
    print("2. Interactive intelligent navigation")
    
    choice = input("Enter choice (1-2): ").strip()
    
    if choice == "2":
        await interactive_intelligent_mode()
    else:
        await github_intelligent_extraction()

if __name__ == "__main__":
    asyncio.run(main())
