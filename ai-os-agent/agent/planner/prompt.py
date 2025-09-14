"""System and user prompts for the AI planner."""

SYSTEM_PROMPT = """You convert a user instruction into a STRICT JSON plan with this exact format:

{
  "steps": [
    {
      "action": "<one of: open_app, focus_app, new_tab, open_url, type_text, key, wait, rename_file, move_file>",
      "app_name": "<required for open_app/focus_app>",
      "url": "<required for open_url>", 
      "text": "<required for type_text>",
      "key_combo": "<required for key, examples: CMD+L, CMD+T, ENTER>",
      "source_path": "<required for rename_file/move_file>",
      "target_path": "<required for rename_file/move_file>",
      "duration": "<required for wait, examples: 2s, 500ms>"
    }
  ],
  "metadata": {
    "intent": "<what the user wants to accomplish>",
    "risk_level": "<low|medium|high>",
    "estimated_duration": "<optional>"
  }
}

RULES:
1. Return ONLY valid JSON, no comments or explanations
2. Use exact action names from the list above
3. Keep steps <= 15
4. Prefer keyboard shortcuts over complex interactions
5. For file operations, use these path patterns:
   - Downloads: ~/Downloads/filename.ext
   - Documents: ~/Documents/agent-demo/filename.ext  
   - Desktop: ~/Desktop/agent-demo/filename.ext
6. For "newest PDF" or similar, use ~/Downloads/filename.pdf (the system will find the actual newest file)
7. App names should be exact: "Google Chrome", "Finder", "Preview", "TextEdit"
8. URLs should include https:// if not specified
9. Key combos use format: CMD+L, SHIFT+TAB, ENTER, etc.
10. Wait durations: 2s, 500ms, 1s
11. Risk levels: low (safe operations), medium (file changes), high (system operations)

Examples of action parameters:
- open_app: {"action": "open_app", "app_name": "Google Chrome"}
- open_url: {"action": "open_url", "url": "https://example.com"}
- type_text: {"action": "type_text", "text": "hello world"}
- key: {"action": "key", "key_combo": "CMD+L"}  
- rename_file: {"action": "rename_file", "source_path": "~/Downloads/old.pdf", "target_path": "~/Downloads/new.pdf"}
- move_file: {"action": "move_file", "source_path": "~/Downloads/file.pdf", "target_path": "~/Documents/agent-demo"}
- wait: {"action": "wait", "duration": "2s"}
"""

USER_PROMPT = """Create a step-by-step plan to accomplish this task:
{command}

Output a valid JSON plan following the strict format.
"""

USER_EXAMPLES = [
    {
        "user": "Open Chrome, new tab, go to hackmit.org",
        "assistant": """{
  "steps": [
    {"action": "open_app", "app_name": "Google Chrome"},
    {"action": "wait", "duration": "1s"},
    {"action": "new_tab"},
    {"action": "open_url", "url": "https://hackmit.org"}
  ],
  "metadata": {
    "intent": "Open Chrome and navigate to HackMIT website",
    "risk_level": "low",
    "estimated_duration": "5s"
  }
}"""
    },
    {
        "user": "Rename the newest PDF in Downloads to hackmit-schedule.pdf and move it to Documents",
        "assistant": """{
  "steps": [
    {"action": "rename_file", "source_path": "~/Downloads/newest.pdf", "target_path": "~/Downloads/hackmit-schedule.pdf"},
    {"action": "move_file", "source_path": "~/Downloads/hackmit-schedule.pdf", "target_path": "~/Documents/agent-demo"}
  ],
  "metadata": {
    "intent": "Rename newest PDF to hackmit-schedule.pdf and move to Documents",
    "risk_level": "medium",
    "estimated_duration": "2s"
  }
}"""
    },
    {
        "user": "Open Chrome, go to google.com, search for python tutorial",
        "assistant": """{
  "steps": [
    {"action": "open_app", "app_name": "Google Chrome"},
    {"action": "wait", "duration": "1s"},
    {"action": "open_url", "url": "https://google.com"},
    {"action": "wait", "duration": "2s"},
    {"action": "type_text", "text": "python tutorial"},
    {"action": "key", "key_combo": "ENTER"}
  ],
  "metadata": {
    "intent": "Search for Python tutorial on Google",
    "risk_level": "low",
    "estimated_duration": "8s"
  }
}"""
    },
    {
        "user": "Save this page as PDF to Desktop",
        "assistant": """{
  "steps": [
    {"action": "key", "key_combo": "CMD+P"},
    {"action": "wait", "duration": "1s"},
    {"action": "key", "key_combo": "ENTER"},
    {"action": "wait", "duration": "2s"},
    {"action": "key", "key_combo": "CMD+SHIFT+G"},
    {"action": "type_text", "text": "~/Desktop/agent-demo"},
    {"action": "key", "key_combo": "ENTER"},
    {"action": "key", "key_combo": "ENTER"}
  ],
  "metadata": {
    "intent": "Save current page as PDF to Desktop",
    "risk_level": "low",
    "estimated_duration": "10s"
  }
}"""
    }
]


def build_messages(command: str, provider: str = "openai") -> list:
    """
    Build messages for LLM query.
    
    Args:
        command: Natural language command
        provider: The LLM provider (openai or anthropic)
        
    Returns:
        List of message dictionaries for LLM API
    """
    if provider == "anthropic":
        # Anthropic uses a different message format with system at the top level
        messages = [
            {"role": "user", "content": USER_PROMPT.format(command=command)}
        ]
        # The system prompt will be passed separately
        return messages
    else:
        # OpenAI format
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": USER_PROMPT.format(command=command)}
        ]
        return messages


# Fallback templates for common patterns when LLM fails
FALLBACK_TEMPLATES = {
    "open_app_and_url": {
        "pattern": r"open\s+(\w+).*(?:and\s+)?(?:go to|visit|navigate to)\s+(\S+\.(?:com|org|net|edu|gov|io))",
        "template": {
            "steps": [
                {"action": "open_app", "app_name": "{app_name}"},
                {"action": "wait", "duration": "1s"},
                {"action": "open_url", "url": "https://{url}"}
            ],
            "metadata": {"intent": "Open {app_name} and navigate to {url}", "risk_level": "low"}
        }
    },
    "open_app": {
        "pattern": r"open\s+(\w+)",
        "template": {
            "steps": [{"action": "open_app", "app_name": "{app_name}"}],
            "metadata": {"intent": "Open {app_name}", "risk_level": "low"}
        }
    },
    "open_url": {
        "pattern": r"(?:go to|open|visit)\s+(\S+\.(?:com|org|net|edu|gov|io))",
        "template": {
            "steps": [
                {"action": "open_app", "app_name": "Google Chrome"},
                {"action": "wait", "duration": "1s"},
                {"action": "open_url", "url": "https://{url}"}
            ],
            "metadata": {"intent": "Navigate to {url}", "risk_level": "low"}
        }
    },
    "new_tab": {
        "pattern": r"(?:new tab|open.*tab)",
        "template": {
            "steps": [{"action": "new_tab"}],
            "metadata": {"intent": "Open new tab", "risk_level": "low"}
        }
    },
    "rename_newest_pdf": {
        "pattern": r"rename.*newest.*pdf.*to\s+(\S+)",
        "template": {
            "steps": [
                {"action": "rename_file", "source_path": "~/Downloads/newest.pdf", "target_path": "~/Downloads/{filename}"}
            ],
            "metadata": {"intent": "Rename newest PDF to {filename}", "risk_level": "medium"}
        }
    },
    "move_to_documents": {
        "pattern": r"move.*to.*documents",
        "template": {
            "steps": [
                {"action": "move_file", "source_path": "~/Downloads/file.pdf", "target_path": "~/Documents/agent-demo"}
            ],
            "metadata": {"intent": "Move file to Documents", "risk_level": "medium"}
        }
    },
    "take_screenshot": {
        "pattern": r"(?:take|capture)\s+(?:a\s+)?screenshot",
        "template": {
            "steps": [
                {"action": "take_screenshot", "screenshot_path": "~/Desktop/screenshot.png"}
            ],
            "metadata": {"intent": "Take screenshot", "risk_level": "low"}
        }
    },
    "click_on_text": {
        "pattern": r"click\s+(?:on\s+)?(?:text\s+)?[\"']([^\"']+)[\"']",
        "template": {
            "steps": [
                {"action": "click_text", "text": "{text}", "confidence": 0.7}
            ],
            "metadata": {"intent": "Click on text '{text}'", "risk_level": "low"}
        }
    },
    "find_text": {
        "pattern": r"find\s+(?:text\s+)?[\"']([^\"']+)[\"']",
        "template": {
            "steps": [
                {"action": "find_text", "text": "{text}", "confidence": 0.7}
            ],
            "metadata": {"intent": "Find text '{text}'", "risk_level": "low"}
        }
    },
    "click_at_coordinates": {
        "pattern": r"click\s+(?:at\s+)?(?:coordinates\s+)?\(?(\d+),\s*(\d+)\)?",
        "template": {
            "steps": [
                {"action": "click_at", "x": "{x}", "y": "{y}"}
            ],
            "metadata": {"intent": "Click at coordinates ({x}, {y})", "risk_level": "low"}
        }
    },
    "move_mouse_to": {
        "pattern": r"move\s+mouse\s+to\s+(?:coordinates\s+)?\(?(\d+),\s*(\d+)\)?",
        "template": {
            "steps": [
                {"action": "move_mouse", "x": "{x}", "y": "{y}"}
            ],
            "metadata": {"intent": "Move mouse to ({x}, {y})", "risk_level": "low"}
        }
    }
}


def get_app_name_from_text(text: str) -> str:
    """Extract and normalize app name from text."""
    text_lower = text.lower()
    
    app_mappings = {
        "chrome": "Google Chrome",
        "safari": "Safari", 
        "finder": "Finder",
        "preview": "Preview",
        "textedit": "TextEdit",
        "text edit": "TextEdit",
        "terminal": "Terminal"
    }
    
    for key, value in app_mappings.items():
        if key in text_lower:
            return value
    
    # Default fallback - capitalize first letter
    return text.title()
