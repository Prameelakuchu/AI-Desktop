"""App manager."""
import os
import shutil
import subprocess
from pathlib import Path
import win32gui
import win32con
from config.settings import APP_ALIASES
from utils.feedback import CommandResult

def launch_app(app_name: str) -> CommandResult:
    """Launch an application by name or alias."""
    try:
        norm_name = app_name.lower().strip()
        target = APP_ALIASES.get(norm_name, norm_name)
        
        # 1. Protocol URI (e.g., ms-settings:, spotify:)
        if ':' in target and not Path(target).is_absolute():
            os.startfile(target)
            return CommandResult(success=True, message=f"Launched: {app_name}")
            
        # 2. Executable in system PATH
        binary_path = shutil.which(target)
        if binary_path:
            subprocess.Popen([binary_path])
            return CommandResult(success=True, message=f"Launched: {app_name}")
            
        # 3. Search Start Menu shortcuts (.lnk)
        start_menu_paths = [
            Path(os.environ.get("APPDATA", "")) / r"Microsoft\Windows\Start Menu\Programs",
            Path(os.environ.get("PROGRAMDATA", "")) / r"Microsoft\Windows\Start Menu\Programs",
        ]
        for directory in start_menu_paths:
            if directory.exists():
                for shortcut in directory.rglob("*.lnk"):
                    if norm_name in shortcut.stem.lower():
                        os.startfile(str(shortcut))
                        return CommandResult(success=True, message=f"Launched: {app_name}")

        # 4. Fallback: try os.startfile directly
        try:
            os.startfile(target)
            return CommandResult(success=True, message=f"Launched: {app_name}")
        except FileNotFoundError:
            pass

        return CommandResult(success=False, message=f"Could not find application: {app_name}")
    except Exception as e:
        return CommandResult(success=False, message=f"Error launching {app_name}: {str(e)}")

def close_app(app_name: str) -> CommandResult:
    """Close an application."""
    def callback(hwnd, ctx):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd).lower()
            cls_name = win32gui.GetClassName(hwnd).lower()
            if app_name.lower() in title or app_name.lower() in cls_name:
                win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
        return True
    try:
        win32gui.EnumWindows(callback, None)
        return CommandResult(success=True, message=f"Sent close signal to {app_name}")
    except Exception as e:
        return CommandResult(success=False, message=f"Error closing {app_name}: {str(e)}")
