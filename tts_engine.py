"""Text-to-speech engine wrapper."""
import threading

try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
except ImportError:
    PYTTSX3_AVAILABLE = False


class TTSEngine:
    """Singleton TTS Engine."""
    
    _instance = None
    _lock = threading.Lock()

    def __new__(cls, *args, **kwargs):
        with cls._lock:
            if not cls._instance:
                cls._instance = super(TTSEngine, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        if hasattr(self, '_initialized') and self._initialized:
            return
        
        self._enabled: bool = True
        self._speaking: bool = False
        self._engine = None
        self._speech_lock = threading.Lock()

        if PYTTSX3_AVAILABLE:
            try:
                self._engine = pyttsx3.init()
                self._engine.setProperty('rate', 175)
            except Exception as e:
                print(f"Error initializing pyttsx3: {e}")
                self._engine = None
                
        self._initialized = True

    @property
    def is_enabled(self) -> bool:
        """Check if TTS is enabled."""
        return self._enabled

    def set_enabled(self, enabled: bool) -> None:
        """Toggle TTS on or off."""
        self._enabled = enabled

    def set_rate(self, rate: int) -> None:
        """Change the speech rate."""
        if self._engine:
            self._engine.setProperty('rate', rate)

    def _speak_worker(self, text: str) -> None:
        """Background worker thread to perform TTS."""
        with self._speech_lock:
            self._speaking = True
            try:
                if self._engine:
                    self._engine.say(text)
                    self._engine.runAndWait()
            except Exception as e:
                print(f"TTS Error: {e}")
            finally:
                self._speaking = False

    def speak(self, text: str) -> None:
        """Speak the provided text using pyttsx3 in a daemon thread."""
        if not self._enabled or not PYTTSX3_AVAILABLE or not self._engine:
            return

        if self._speaking:
            # Skip or could queue here. We skip if already speaking.
            return

        thread = threading.Thread(target=self._speak_worker, args=(text,), daemon=True)
        thread.start()

# Export a default instance
engine = TTSEngine()
