import threading
import json
import logging
from typing import Callable, Optional

try:
    import vosk
    import sounddevice as sd
    _HAS_VOSK_AUDIO = True
except ImportError:
    _HAS_VOSK_AUDIO = False

try:
    from config import settings
except ImportError:
    class DummySettings:
        VOSK_MODEL_DIR = "models/vosk-model"
    settings = DummySettings()

logger = logging.getLogger(__name__)

class VoiceEngine:
    """
    Handles local offline speech recognition using Vosk.
    """

    def __init__(self, callback: Callable[[str], None]):
        """
        Initializes the VoiceEngine.
        
        Args:
            callback (Callable[[str], None]): Function to call with recognized text.
        """
        self._callback = callback
        self._listening = False
        self._thread: Optional[threading.Thread] = None
        self._model = None
        self._available = _HAS_VOSK_AUDIO
        
        if not self._available:
            logger.warning("Vosk or sounddevice not installed. Voice features disabled.")

    def start_listening(self):
        """Starts listening for voice commands in a background thread."""
        if not self._available:
            logger.warning("Cannot start listening: Voice dependencies missing.")
            return
            
        if self._listening:
            return
            
        if self._model is None:
            model_dir = getattr(settings, 'VOSK_MODEL_DIR', 'models/vosk-model')
            try:
                self._model = vosk.Model(model_dir)
            except Exception as e:
                logger.error(f"Failed to load Vosk model from {model_dir}: {e}. Ensure the model is downloaded and extracted there.")
                self._available = False
                return

        self._listening = True
        self._thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._thread.start()
        logger.info("Voice engine started listening.")

    def stop_listening(self):
        """Stops the voice engine listening loop."""
        self._listening = False
        if self._thread and self._thread.is_alive():
            # Thread will exit on next loop iteration
            pass
        logger.info("Voice engine stopped listening.")

    def _listen_loop(self):
        """Main audio processing loop running in background thread."""
        try:
            recognizer = vosk.KaldiRecognizer(self._model, 16000)
            
            with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16', channels=1) as stream:
                while self._listening:
                    # Read 8000 frames (0.5 seconds at 16kHz)
                    data, overflowed = stream.read(8000)
                    if overflowed:
                        logger.warning("Audio buffer overflow")
                        
                    if recognizer.AcceptWaveform(bytes(data)):
                        result_json = recognizer.Result()
                        result_dict = json.loads(result_json)
                        text = result_dict.get('text', '').strip()
                        
                        if text:
                            self._callback(text)
                            
        except Exception as e:
            logger.error(f"Error in voice listening loop: {e}")
            self._listening = False

    @property
    def is_available(self) -> bool:
        """Returns True if voice dependencies and model are available."""
        return self._available
        
    @property
    def is_listening(self) -> bool:
        """Returns True if currently listening for voice input."""
        return self._listening
