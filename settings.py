"""Central configuration for the entire project."""
from pathlib import Path

APP_ALIASES: dict[str, str] = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "calc": "calc.exe",
    "paint": "mspaint.exe",
    "task manager": "taskmgr.exe",
    "cmd": "cmd.exe",
    "command prompt": "cmd.exe",
    "terminal": "wt.exe",
    "powershell": "powershell.exe",
    "chrome": "chrome.exe",
    "google chrome": "chrome.exe",
    "edge": "msedge.exe",
    "microsoft edge": "msedge.exe",
    "firefox": "firefox.exe",
    "brave": "brave.exe",
    "code": "code.cmd",
    "vs code": "code.cmd",
    "visual studio code": "code.cmd",
    "word": "winword.exe",
    "excel": "excel.exe",
    "powerpoint": "powerpnt.exe",
    "outlook": "outlook.exe",
    "file explorer": "explorer.exe",
    "explorer": "explorer.exe",
    "snipping tool": "snippingtool.exe",
    "settings": "ms-settings:",
    "store": "ms-windows-store:",
    "spotify": "spotify:",
    "teams": "msteams:",
    "control panel": "control.exe",
    "device manager": "devmgmt.msc",
    "disk management": "diskmgmt.msc",
    "recycle bin": "shell:RecycleBinFolder",
}

INTENT_TEMPLATES: dict[str, list[str]] = {
    "OPEN_APP": ["open an application", "launch a program", "start an app", "run a software", "fire up an app"],
    "CLOSE_WINDOW": ["close the window", "exit the app", "quit the program", "terminate the process", "shut down the app"],
    "MINIMIZE_ALL": ["minimize all windows", "show the desktop", "hide all windows", "clear the screen", "go to desktop"],
    "MAXIMIZE_WINDOW": ["maximize the window", "make window fullscreen", "enlarge the window", "expand the window"],
    "MINIMIZE_WINDOW": ["minimize this window", "shrink the window", "hide this window", "put window in taskbar"],
    "SWITCH_WINDOW": ["switch to a window", "focus on an app", "bring window to front", "change to another window", "go to an app"],
    "SEARCH_WEB": ["search the web", "look something up online", "google something", "find information online", "search the internet"],
    "OPEN_URL": ["open a website", "go to a web address", "navigate to a URL", "visit a webpage"],
    "OPEN_FOLDER": ["open a folder", "navigate to a directory", "show my files", "open file explorer", "browse my folders"],
    "LOCK_SCREEN": ["lock the screen", "lock my computer", "secure the workstation"],
    "VOLUME_UP": ["increase the volume", "turn up the sound", "make it louder", "raise the volume"],
    "VOLUME_DOWN": ["decrease the volume", "turn down the sound", "make it quieter", "lower the volume"],
    "VOLUME_MUTE": ["mute the sound", "silence the audio", "turn off sound"],
    "SCREENSHOT": ["take a screenshot", "capture the screen", "grab a screenshot", "snapshot the screen"],
    "LIST_WINDOWS": ["list open windows", "show running apps", "what windows are open", "what apps are running"],
    "SHUTDOWN": ["shut down the computer", "power off the PC", "turn off the computer"],
    "RESTART": ["restart the computer", "reboot the PC", "reboot the system"],
    "LOG_OFF": ["log off", "sign out", "log out of Windows"],
}

SENSITIVE_ACTIONS: set[str] = {"SHUTDOWN", "RESTART", "LOG_OFF", "CLOSE_ALL"}

FOLDER_ALIASES: dict[str, str] = {
    "downloads": str(Path.home() / "Downloads"),
    "documents": str(Path.home() / "Documents"),
    "desktop": str(Path.home() / "Desktop"),
    "pictures": str(Path.home() / "Pictures"),
    "music": str(Path.home() / "Music"),
    "videos": str(Path.home() / "Videos"),
    "home": str(Path.home()),
}

SEARCH_ENGINES: dict[str, str] = {
    "google": "https://www.google.com/search?q={}",
    "bing": "https://www.bing.com/search?q={}",
    "duckduckgo": "https://duckduckgo.com/?q={}",
    "youtube": "https://www.youtube.com/results?search_query={}",
}

DEFAULT_SEARCH_ENGINE: str = "google"

VOSK_MODEL_URL: str = "https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip"
VOSK_MODEL_DIR: str = str(Path.home() / ".vosk" / "models" / "vosk-model-small-en-us-0.15")

SEMANTIC_CONFIDENCE_THRESHOLD: float = 0.45
