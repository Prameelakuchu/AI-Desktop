"""Window manager."""
import win32gui
import win32con
import win32process
import win32api
import win32com.client
from typing import Optional
from utils.feedback import CommandResult

def get_all_windows() -> list[dict]:
    """Get all visible top-level windows."""
    windows = []
    def callback(hwnd, ctx):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd)
            if title:
                cls_name = win32gui.GetClassName(hwnd)
                windows.append({"hwnd": hwnd, "title": title, "class_name": cls_name})
        return True
    win32gui.EnumWindows(callback, None)
    return windows

def _find_window_by_title(partial_title: str) -> Optional[int]:
    """Find a window by partial title."""
    windows = get_all_windows()
    for w in windows:
        if partial_title.lower() in w["title"].lower():
            return w["hwnd"]
    return None

def _force_foreground(hwnd: int) -> bool:
    """Force a window to the foreground."""
    try:
        current_thread = win32api.GetCurrentThreadId()
        window_thread = win32process.GetWindowThreadProcessId(hwnd)[0]
        
        if current_thread != window_thread:
            win32process.AttachThreadInput(current_thread, window_thread, True)
            
        win32api.keybd_event(win32con.VK_MENU, 0, 0, 0)
        win32api.keybd_event(win32con.VK_MENU, 0, win32con.KEYEVENTF_KEYUP, 0)
        
        win32gui.SetForegroundWindow(hwnd)
        
        if current_thread != window_thread:
            win32process.AttachThreadInput(current_thread, window_thread, False)
        return True
    except Exception:
        return False

def switch_to_window(target: str) -> CommandResult:
    """Switch to a window by name."""
    try:
        hwnd = _find_window_by_title(target)
        if hwnd:
            if win32gui.IsIconic(hwnd):
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            _force_foreground(hwnd)
            return CommandResult(success=True, message=f"Switched to window: {target}")
        return CommandResult(success=False, message=f"Window not found: {target}")
    except Exception as e:
        return CommandResult(success=False, message=f"Error switching window: {str(e)}")

def minimize_all_windows() -> CommandResult:
    """Minimize all windows."""
    try:
        shell = win32com.client.Dispatch("Shell.Application")
        shell.ToggleDesktop()
        return CommandResult(success=True, message="Toggled desktop visibility.")
    except Exception as e:
        return CommandResult(success=False, message=f"Error minimizing all windows: {str(e)}")

def minimize_window(target: str) -> CommandResult:
    """Minimize a window by name."""
    try:
        hwnd = _find_window_by_title(target)
        if hwnd:
            win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
            return CommandResult(success=True, message=f"Minimized window: {target}")
        return CommandResult(success=False, message=f"Window not found: {target}")
    except Exception as e:
        return CommandResult(success=False, message=f"Error minimizing window: {str(e)}")

def maximize_window(target: str) -> CommandResult:
    """Maximize a window by name."""
    try:
        hwnd = _find_window_by_title(target)
        if hwnd:
            win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
            return CommandResult(success=True, message=f"Maximized window: {target}")
        return CommandResult(success=False, message=f"Window not found: {target}")
    except Exception as e:
        return CommandResult(success=False, message=f"Error maximizing window: {str(e)}")

def close_window(target: str) -> CommandResult:
    """Close a window by name."""
    try:
        hwnd = _find_window_by_title(target)
        if hwnd:
            win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
            return CommandResult(success=True, message=f"Closed window: {target}")
        return CommandResult(success=False, message=f"Window not found: {target}")
    except Exception as e:
        return CommandResult(success=False, message=f"Error closing window: {str(e)}")

def list_windows() -> CommandResult:
    """List all windows."""
    try:
        windows = get_all_windows()
        result = "Visible windows:\n"
        for i, w in enumerate(windows, 1):
            result += f"{i}. {w['title']}\n"
        return CommandResult(success=True, message=result)
    except Exception as e:
        return CommandResult(success=False, message=f"Error listing windows: {str(e)}")
