"""File operations with undo support."""

import os
import shutil
import glob
import logging
from pathlib import Path
from typing import Tuple, Optional, List
from datetime import datetime

logger = logging.getLogger(__name__)


def newest_in_downloads() -> Optional[str]:
    """
    Find the newest file in the Downloads directory.
    
    Returns:
        Path to newest file, or None if no files found
    """
    downloads_path = os.path.expanduser("~/Downloads")
    
    if not os.path.exists(downloads_path):
        logger.warning("Downloads directory does not exist")
        return None
    
    try:
        # Get all files (not directories) in Downloads
        files = []
        for item in os.listdir(downloads_path):
            item_path = os.path.join(downloads_path, item)
            if os.path.isfile(item_path):
                files.append(item_path)
        
        if not files:
            logger.info("No files found in Downloads")
            return None
        
        # Sort by modification time, newest first
        files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
        newest_file = files[0]
        
        logger.info(f"Newest file in Downloads: {os.path.basename(newest_file)}")
        return newest_file
        
    except Exception as e:
        logger.error(f"Error finding newest file in Downloads: {e}")
        return None


def newest_pdf_in_downloads() -> Optional[str]:
    """
    Find the newest PDF file in the Downloads directory.
    
    Returns:
        Path to newest PDF, or None if no PDFs found
    """
    downloads_path = os.path.expanduser("~/Downloads")
    
    if not os.path.exists(downloads_path):
        logger.warning("Downloads directory does not exist")
        return None
    
    try:
        # Find all PDF files
        pdf_pattern = os.path.join(downloads_path, "*.pdf")
        pdf_files = glob.glob(pdf_pattern)
        
        if not pdf_files:
            logger.info("No PDF files found in Downloads")
            return None
        
        # Sort by modification time, newest first
        pdf_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
        newest_pdf = pdf_files[0]
        
        logger.info(f"Newest PDF in Downloads: {os.path.basename(newest_pdf)}")
        return newest_pdf
        
    except Exception as e:
        logger.error(f"Error finding newest PDF in Downloads: {e}")
        return None


def rename_file(source_path: str, target_path: str) -> Tuple[bool, str, Optional[dict]]:
    """
    Rename a file and return undo information.
    
    Args:
        source_path: Current file path
        target_path: New file path
        
    Returns:
        Tuple of (success, message, undo_info)
    """
    try:
        source_path = os.path.expanduser(source_path)
        target_path = os.path.expanduser(target_path)
        
        # Check source exists
        if not os.path.exists(source_path):
            return False, f"Source file does not exist: {source_path}", None
        
        # Check source is a file
        if not os.path.isfile(source_path):
            return False, f"Source is not a file: {source_path}", None
        
        # Check target directory exists, create if needed
        target_dir = os.path.dirname(target_path)
        if target_dir and not os.path.exists(target_dir):
            os.makedirs(target_dir, exist_ok=True)
            logger.info(f"Created directory: {target_dir}")
        
        # Check if target already exists
        if os.path.exists(target_path):
            logger.warning(f"Target file already exists: {target_path}")
            return False, f"Target file already exists: {target_path}", None
        
        # Prepare undo info before rename
        undo_info = {
            "operation": "rename",
            "source": target_path,  # After rename, this will be the source for undo
            "target": source_path,  # After rename, this will be the target for undo  
            "timestamp": datetime.now().isoformat()
        }
        
        # Perform rename
        shutil.move(source_path, target_path)
        
        logger.info(f"Renamed {source_path} → {target_path}")
        return True, f"Renamed {os.path.basename(source_path)} → {os.path.basename(target_path)}", undo_info
        
    except Exception as e:
        logger.error(f"Error renaming file: {e}")
        return False, f"Error renaming file: {str(e)}", None


def move_file(source_path: str, target_dir: str) -> Tuple[bool, str, Optional[dict]]:
    """
    Move a file to a different directory and return undo information.
    
    Args:
        source_path: Current file path
        target_dir: Target directory
        
    Returns:
        Tuple of (success, message, undo_info)
    """
    try:
        source_path = os.path.expanduser(source_path)
        target_dir = os.path.expanduser(target_dir)
        
        # Check source exists
        if not os.path.exists(source_path):
            return False, f"Source file does not exist: {source_path}", None
            
        # Check source is a file
        if not os.path.isfile(source_path):
            return False, f"Source is not a file: {source_path}", None
        
        # Create target directory if needed
        if not os.path.exists(target_dir):
            os.makedirs(target_dir, exist_ok=True)
            logger.info(f"Created directory: {target_dir}")
        
        # Check target is a directory
        if not os.path.isdir(target_dir):
            return False, f"Target is not a directory: {target_dir}", None
        
        # Build target path
        filename = os.path.basename(source_path)
        target_path = os.path.join(target_dir, filename)
        
        # Check if target already exists
        if os.path.exists(target_path):
            return False, f"Target file already exists: {target_path}", None
        
        # Prepare undo info before move
        undo_info = {
            "operation": "move",
            "source": target_path,  # After move, this will be the source for undo
            "target": os.path.dirname(source_path),  # Original directory for undo
            "timestamp": datetime.now().isoformat()
        }
        
        # Perform move
        shutil.move(source_path, target_path)
        
        logger.info(f"Moved {source_path} → {target_path}")
        return True, f"Moved {filename} to {target_dir}", undo_info
        
    except Exception as e:
        logger.error(f"Error moving file: {e}")
        return False, f"Error moving file: {str(e)}", None


def copy_file(source_path: str, target_path: str) -> Tuple[bool, str]:
    """
    Copy a file to a new location.
    
    Args:
        source_path: Source file path
        target_path: Target file path
        
    Returns:
        Tuple of (success, message)
    """
    try:
        source_path = os.path.expanduser(source_path)
        target_path = os.path.expanduser(target_path)
        
        # Check source exists
        if not os.path.exists(source_path):
            return False, f"Source file does not exist: {source_path}"
            
        # Check source is a file
        if not os.path.isfile(source_path):
            return False, f"Source is not a file: {source_path}"
        
        # Create target directory if needed
        target_dir = os.path.dirname(target_path)
        if target_dir and not os.path.exists(target_dir):
            os.makedirs(target_dir, exist_ok=True)
        
        # Perform copy
        shutil.copy2(source_path, target_path)
        
        logger.info(f"Copied {source_path} → {target_path}")
        return True, f"Copied {os.path.basename(source_path)} to {target_path}"
        
    except Exception as e:
        logger.error(f"Error copying file: {e}")
        return False, f"Error copying file: {str(e)}"


def undo_file_operation(undo_info: dict) -> Tuple[bool, str]:
    """
    Undo a file operation using undo information.
    
    Args:
        undo_info: Dictionary containing undo information
        
    Returns:
        Tuple of (success, message)
    """
    try:
        operation = undo_info.get("operation")
        source = undo_info.get("source")  
        target = undo_info.get("target")
        
        if not all([operation, source, target]):
            return False, "Invalid undo information"
        
        if not isinstance(source, str) or not isinstance(target, str):
            return False, "Invalid undo paths"
        
        if operation in ["rename", "move"]:
            # For rename/move, we reverse the operation
            if not os.path.exists(source):
                return False, f"Cannot undo: file not found at {source}"
            
            if operation == "move":
                # Move back to original directory
                original_filename = os.path.basename(source)
                target_path = os.path.join(target, original_filename)
            else:
                # Rename back to original name
                target_path = target
            
            shutil.move(source, target_path)
            logger.info(f"Undid {operation}: {source} → {target_path}")
            return True, f"Undid {operation} operation"
        
        else:
            return False, f"Cannot undo operation type: {operation}"
        
    except Exception as e:
        logger.error(f"Error undoing file operation: {e}")
        return False, f"Error undoing operation: {str(e)}"


def safe_expand_path(path: str, allowed_roots: List[str]) -> Optional[str]:
    """
    Safely expand a user path and verify it's within allowed roots.
    
    Args:
        path: Path to expand
        allowed_roots: List of allowed root directories
        
    Returns:
        Expanded path if allowed, None otherwise
    """
    try:
        expanded = os.path.expanduser(path)
        abs_path = os.path.abspath(expanded)
        
        # Check if path is within allowed roots
        for root in allowed_roots:
            abs_root = os.path.abspath(os.path.expanduser(root))
            if abs_path.startswith(abs_root):
                return abs_path
        
        logger.warning(f"Path not allowed: {abs_path}")
        return None
        
    except Exception as e:
        logger.error(f"Error expanding path {path}: {e}")
        return None


def get_file_info(file_path: str) -> dict:
    """
    Get information about a file.
    
    Args:
        file_path: Path to the file
        
    Returns:
        Dictionary with file information
    """
    try:
        file_path = os.path.expanduser(file_path)
        if not os.path.exists(file_path):
            return {"exists": False}
        
        stat = os.stat(file_path)
        return {
            "exists": True,
            "is_file": os.path.isfile(file_path),
            "is_dir": os.path.isdir(file_path),
            "size": stat.st_size,
            "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "created": datetime.fromtimestamp(stat.st_ctime).isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting file info for {file_path}: {e}")
        return {"exists": False, "error": str(e)}
