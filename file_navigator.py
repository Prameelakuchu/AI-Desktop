"""File navigator."""
import os
import subprocess
from pathlib import Path
from config.settings import FOLDER_ALIASES
from utils.feedback import CommandResult

def open_folder(folder_name: str) -> CommandResult:
    """Open a folder by name or path."""
    try:
        target = FOLDER_ALIASES.get(folder_name.lower().strip(), folder_name)
        path = Path(target).expanduser().resolve()
        
        if path.exists() and path.is_dir():
            os.startfile(str(path))
            return CommandResult(success=True, message=f"Opened folder: {path}")
        return CommandResult(success=False, message=f"Folder not found: {path}")
    except Exception as e:
        return CommandResult(success=False, message=f"Error opening folder: {str(e)}")

def open_file_selected(file_path: str) -> CommandResult:
    """Open a folder with the specified file selected."""
    try:
        path = Path(file_path).expanduser().resolve()
        if path.exists():
            subprocess.Popen(['explorer.exe', f'/select,{str(path)}'])
            return CommandResult(success=True, message=f"Opened file location: {path}")
        return CommandResult(success=False, message=f"File not found: {path}")
    except Exception as e:
        return CommandResult(success=False, message=f"Error selecting file: {str(e)}")

def list_recent_files(folder: str, count: int = 10) -> CommandResult:
    """List recent files in a folder."""
    try:
        path = Path(folder).expanduser().resolve()
        if not (path.exists() and path.is_dir()):
            return CommandResult(success=False, message=f"Folder not found: {path}")
            
        files = []
        for file in path.iterdir():
            if file.is_file():
                files.append(file)
                
        files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        recent = files[:count]
        
        msg = f"Recent files in {path}:\n"
        for i, f in enumerate(recent, 1):
            msg += f"{i}. {f.name}\n"
            
        return CommandResult(success=True, message=msg)
    except Exception as e:
        return CommandResult(success=False, message=f"Error listing recent files: {str(e)}")
