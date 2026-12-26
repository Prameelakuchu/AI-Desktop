"""Browser controller."""
import webbrowser
import urllib.parse
from config.settings import SEARCH_ENGINES, DEFAULT_SEARCH_ENGINE
from utils.feedback import CommandResult

SITE_SHORTCUTS = {
    "youtube": "https://www.youtube.com",
    "gmail": "https://mail.google.com",
    "google": "https://www.google.com",
    "github": "https://github.com",
    "twitter": "https://twitter.com",
    "x": "https://x.com",
    "reddit": "https://www.reddit.com",
    "facebook": "https://www.facebook.com",
    "instagram": "https://www.instagram.com",
    "linkedin": "https://www.linkedin.com",
    "whatsapp": "https://web.whatsapp.com",
    "netflix": "https://www.netflix.com",
    "amazon": "https://www.amazon.com",
    "stackoverflow": "https://stackoverflow.com",
    "chatgpt": "https://chat.openai.com",
    "wikipedia": "https://www.wikipedia.org",
}

def open_url(url: str) -> CommandResult:
    """Open a URL in the browser."""
    try:
        url_lower = url.lower().strip()
        if url_lower in SITE_SHORTCUTS:
            final_url = SITE_SHORTCUTS[url_lower]
        elif not url.startswith(('http://', 'https://')):
            final_url = f"https://{url}"
        else:
            final_url = url
            
        webbrowser.open_new_tab(final_url)
        return CommandResult(success=True, message=f"Opened URL: {final_url}")
    except Exception as e:
        return CommandResult(success=False, message=f"Error opening URL: {str(e)}")

def search_web(query: str, engine: str = None) -> CommandResult:
    """Search the web."""
    try:
        if not engine or engine not in SEARCH_ENGINES:
            engine = DEFAULT_SEARCH_ENGINE
            
        search_url = SEARCH_ENGINES[engine].format(urllib.parse.quote_plus(query))
        webbrowser.open_new_tab(search_url)
        return CommandResult(success=True, message=f"Searched for '{query}' using {engine}")
    except Exception as e:
        return CommandResult(success=False, message=f"Error searching web: {str(e)}")
