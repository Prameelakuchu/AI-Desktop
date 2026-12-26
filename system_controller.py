"""System controller."""
import subprocess
import ctypes
import pyautogui
from datetime import datetime
from pathlib import Path
from utils.feedback import CommandResult

def lock_screen() -> CommandResult:
    """Lock the workstation."""
    try:
        ctypes.windll.user32.LockWorkStation()
        return CommandResult(success=True, message="Locked screen.")
    except Exception as e:
        return CommandResult(success=False, message=f"Error locking screen: {str(e)}")

def take_screenshot() -> CommandResult:
    """Take a screenshot."""
    try:
        desktop = Path.home() / 'Desktop'
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = desktop / f'screenshot_{timestamp}.png'
        
        screenshot = pyautogui.screenshot()
        screenshot.save(filename)
        return CommandResult(success=True, message=f"Screenshot saved to {filename}")
    except Exception as e:
        return CommandResult(success=False, message=f"Error taking screenshot: {str(e)}")

def volume_up() -> CommandResult:
    """Increase system volume."""
    try:
        for _ in range(3):
            pyautogui.press('volumeup')
        return CommandResult(success=True, message="Volume increased.")
    except Exception as e:
        return CommandResult(success=False, message=f"Error increasing volume: {str(e)}")

def volume_down() -> CommandResult:
    """Decrease system volume."""
    try:
        for _ in range(3):
            pyautogui.press('volumedown')
        return CommandResult(success=True, message="Volume decreased.")
    except Exception as e:
        return CommandResult(success=False, message=f"Error decreasing volume: {str(e)}")

def volume_mute() -> CommandResult:
    """Mute system volume."""
    try:
        pyautogui.press('volumemute')
        return CommandResult(success=True, message="Volume toggled mute.")
    except Exception as e:
        return CommandResult(success=False, message=f"Error muting volume: {str(e)}")

def shutdown_computer() -> CommandResult:
    """Shutdown the computer."""
    try:
        subprocess.run(['shutdown', '/s', '/t', '5'], check=True)
        return CommandResult(success=True, message="Initiated shutdown in 5 seconds.")
    except Exception as e:
        return CommandResult(success=False, message=f"Error initiating shutdown: {str(e)}")

def restart_computer() -> CommandResult:
    """Restart the computer."""
    try:
        subprocess.run(['shutdown', '/r', '/t', '5'], check=True)
        return CommandResult(success=True, message="Initiated restart in 5 seconds.")
    except Exception as e:
        return CommandResult(success=False, message=f"Error initiating restart: {str(e)}")

def log_off() -> CommandResult:
    """Log off the current user."""
    try:
        subprocess.run(['shutdown', '/l'], check=True)
        return CommandResult(success=True, message="Initiated log off.")
    except Exception as e:
        return CommandResult(success=False, message=f"Error initiating log off: {str(e)}")

def cancel_shutdown() -> CommandResult:
    """Cancel a pending shutdown/restart."""
    try:
        subprocess.run(['shutdown', '/a'], check=True)
        return CommandResult(success=True, message="Cancelled shutdown/restart.")
    except Exception as e:
        return CommandResult(success=False, message=f"Error cancelling shutdown: {str(e)}")
