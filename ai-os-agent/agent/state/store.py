"""Persistent state management and undo logging."""

import json
import os
import logging
from pathlib import Path
from typing import Optional, Dict, Any, List
from datetime import datetime

logger = logging.getLogger(__name__)


class StateStore:
    """Manages persistent agent state and undo operations."""
    
    def __init__(self, data_dir: Optional[str] = None):
        """Initialize the state store."""
        if data_dir is None:
            # Default to data directory in project root
            project_root = Path(__file__).parent.parent.parent
            self.data_dir = project_root / "data"
        else:
            self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        self.state_file = self.data_dir / "state.json"
        self.undo_file = self.data_dir / "undo.log.jsonl"
        
        self._state = self._load_state()
        
    def _load_state(self) -> Dict[str, Any]:
        """Load state from disk."""
        try:
            if self.state_file.exists():
                with open(self.state_file, 'r') as f:
                    state = json.load(f)
                logger.debug("Loaded state from disk")
                return state
        except Exception as e:
            logger.warning(f"Failed to load state: {e}")
        
        # Return default state
        return {
            "last_app": None,
            "last_file": None,  
            "last_url": None,
            "last_directory": None,
            "created_at": datetime.now().isoformat(),
            "session_count": 0
        }
    
    def _save_state(self):
        """Save state to disk."""
        try:
            self._state["updated_at"] = datetime.now().isoformat()
            with open(self.state_file, 'w') as f:
                json.dump(self._state, f, indent=2)
            logger.debug("Saved state to disk")
        except Exception as e:
            logger.error(f"Failed to save state: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a value from state."""
        return self._state.get(key, default)
    
    def set(self, key: str, value: Any):
        """Set a value in state."""
        self._state[key] = value
        self._save_state()
        
    def update(self, updates: Dict[str, Any]):
        """Update multiple state values."""
        self._state.update(updates)
        self._save_state()
    
    # Convenience methods for common state
    def get_last_app(self) -> Optional[str]:
        """Get the last used app."""
        return self.get("last_app")
    
    def set_last_app(self, app_name: str):
        """Set the last used app."""
        self.set("last_app", app_name)
    
    def get_last_file(self) -> Optional[str]:
        """Get the last touched file."""
        return self.get("last_file")
    
    def set_last_file(self, file_path: str):
        """Set the last touched file."""
        self.set("last_file", file_path)
    
    def get_last_url(self) -> Optional[str]:
        """Get the last visited URL."""
        return self.get("last_url")
    
    def set_last_url(self, url: str):
        """Set the last visited URL."""
        self.set("last_url", url)
    
    def get_last_directory(self) -> Optional[str]:
        """Get the last used directory."""
        return self.get("last_directory")
    
    def set_last_directory(self, directory: str):
        """Set the last used directory."""
        self.set("last_directory", directory)
    
    def increment_session_count(self):
        """Increment the session counter."""
        count = self.get("session_count", 0) + 1
        self.set("session_count", count)
        
    def clear_state(self):
        """Clear all state (keeping session count)."""
        session_count = self.get("session_count", 0)
        self._state = {
            "last_app": None,
            "last_file": None,
            "last_url": None, 
            "last_directory": None,
            "session_count": session_count,
            "cleared_at": datetime.now().isoformat()
        }
        self._save_state()
    
    # Undo logging methods
    def append_undo(self, operation: Dict[str, Any]):
        """Append an undo operation to the log."""
        try:
            operation["timestamp"] = datetime.now().isoformat()
            operation["session"] = self.get("session_count", 0)
            
            with open(self.undo_file, 'a') as f:
                f.write(json.dumps(operation) + '\n')
                
            logger.debug(f"Logged undo operation: {operation.get('operation', 'unknown')}")
            
        except Exception as e:
            logger.error(f"Failed to log undo operation: {e}")
    
    def get_undo_operations(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent undo operations."""
        operations = []
        
        try:
            if not self.undo_file.exists():
                return operations
                
            with open(self.undo_file, 'r') as f:
                lines = f.readlines()
            
            # Get the last 'limit' lines
            recent_lines = lines[-limit:] if len(lines) > limit else lines
            
            for line in reversed(recent_lines):
                line = line.strip()
                if line:
                    try:
                        op = json.loads(line)
                        operations.append(op)
                    except json.JSONDecodeError:
                        logger.warning(f"Failed to parse undo line: {line}")
                        
        except Exception as e:
            logger.error(f"Failed to read undo log: {e}")
        
        return operations
    
    def pop_last_undo(self) -> Optional[Dict[str, Any]]:
        """Get and remove the last undo operation."""
        try:
            if not self.undo_file.exists():
                return None
            
            with open(self.undo_file, 'r') as f:
                lines = f.readlines()
            
            if not lines:
                return None
            
            # Get the last line
            last_line = lines[-1].strip()
            if not last_line:
                return None
            
            # Remove the last line by rewriting the file
            with open(self.undo_file, 'w') as f:
                f.writelines(lines[:-1])
            
            # Parse and return the operation
            operation = json.loads(last_line)
            logger.debug(f"Popped undo operation: {operation.get('operation', 'unknown')}")
            return operation
            
        except Exception as e:
            logger.error(f"Failed to pop undo operation: {e}")
            return None
    
    def clear_undo_log(self):
        """Clear the undo log."""
        try:
            if self.undo_file.exists():
                self.undo_file.unlink()
            logger.info("Cleared undo log")
        except Exception as e:
            logger.error(f"Failed to clear undo log: {e}")
    
    def get_state_summary(self) -> Dict[str, Any]:
        """Get a summary of current state."""
        last_file = self.get_last_file()
        return {
            "last_app": self.get_last_app(),
            "last_file": os.path.basename(last_file) if last_file else None,
            "last_url": self.get_last_url(),
            "last_directory": self.get_last_directory(),
            "session_count": self.get("session_count", 0),
            "undo_operations_count": len(self.get_undo_operations(100))
        }


# Global state store instance
_state_store: Optional[StateStore] = None


def get_state_store(data_dir: Optional[str] = None) -> StateStore:
    """Get the global state store instance."""
    global _state_store
    if _state_store is None:
        _state_store = StateStore(data_dir)
    return _state_store


def reset_state_store():
    """Reset the global state store (for testing)."""
    global _state_store
    _state_store = None


# Convenience functions for common operations
def get_last_app() -> Optional[str]:
    """Get the last used app."""
    return get_state_store().get_last_app()


def set_last_app(app_name: str):
    """Set the last used app."""
    get_state_store().set_last_app(app_name)


def get_last_file() -> Optional[str]:
    """Get the last touched file."""
    return get_state_store().get_last_file()


def set_last_file(file_path: str):
    """Set the last touched file.""" 
    get_state_store().set_last_file(file_path)


def get_last_url() -> Optional[str]:
    """Get the last visited URL."""
    return get_state_store().get_last_url()


def set_last_url(url: str):
    """Set the last visited URL."""
    get_state_store().set_last_url(url)


def append_undo(operation: Dict[str, Any]):
    """Append an undo operation."""
    get_state_store().append_undo(operation)


def pop_last_undo() -> Optional[Dict[str, Any]]:
    """Pop the last undo operation."""
    return get_state_store().pop_last_undo()
