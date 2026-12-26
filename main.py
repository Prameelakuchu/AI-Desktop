"""
Entry point for the AI Desktop Agent.
"""
import threading
import sys
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.intent_engine import IntentEngine
from core.command_router import CommandRouter
from core.voice_engine import VoiceEngine
from ui.app_window import AgentWindow
from utils.tts_engine import TTSEngine
from utils.feedback import CommandResult

class DesktopAgent:
    """The main desktop agent class combining UI and core components."""
    
    def __init__(self) -> None:
        self.intent_engine = IntentEngine()
        self.command_router = CommandRouter()
        self.tts_engine = TTSEngine()
        self.voice_engine = VoiceEngine(callback=self._on_voice_result)
        
        self.window = AgentWindow(
            on_command=self._process_command,
            on_voice_toggle=self._toggle_voice
        )
        self._voice_active = False
        
    def _process_command(self, text: str) -> None:
        self.window.add_message('You', text)
        self.window.set_status('⚙️ Processing...')
        
        def task():
            try:
                # Check for pending confirmation
                if self.command_router.has_pending_confirmation:
                    result = self.command_router.confirm(text)
                    msg_type = 'success' if result.success else 'error'
                    self.window.after(0, lambda r=result, m=msg_type: self.window.add_message('Agent', r.message, m))
                    self.window.after(0, lambda: self.window.set_status('🟢 Ready'))
                    return
                    
                parsed = self.intent_engine.parse(text)
                result = self.command_router.route(parsed)
                
                msg_type = 'success' if result.success else 'error'
                self.window.after(0, lambda r=result, m=msg_type: self.window.add_message('Agent', r.message, m))
                
                # Speak the result if TTS is enabled
                if self.tts_engine.is_enabled:
                    self.tts_engine.speak(result.message)
            except Exception as e:
                self.window.after(0, lambda err=e: self.window.add_message('Agent', f"An error occurred: {err}", 'error'))
                
            self.window.after(0, lambda: self.window.set_status('🟢 Ready'))
            
        threading.Thread(target=task, daemon=True).start()

    def _on_voice_result(self, text: str) -> None:
        """Callback from voice engine when text is recognized."""
        if text:
            self.window.after(0, self._process_command, text)
            
    def _toggle_voice(self) -> None:
        """Toggle voice recognition on or off."""
        try:
            if not self.voice_engine.is_available:
                self.window.add_message('Agent', 
                    "Voice input is not available. Install 'vosk' and 'sounddevice', then download the Vosk model. See README.md for details.", 
                    'warning')
                return
                
            self._voice_active = not self._voice_active
            if self._voice_active:
                self.voice_engine.start_listening()
                self.window.set_voice_active(True)
                self.window.set_status('🎤 Listening...')
                self.window.add_message('Agent', 'Voice recognition activated. Speak your command.', 'info')
            else:
                self.voice_engine.stop_listening()
                self.window.set_voice_active(False)
                self.window.set_status('🟢 Ready')
                self.window.add_message('Agent', 'Voice recognition deactivated.', 'info')
        except Exception as e:
            self._voice_active = False
            self.window.set_voice_active(False)
            self.window.set_status('🟢 Ready')
            self.window.add_message('Agent', f"Voice error: {e}", 'error')

    def run(self) -> None:
        """Start the agent."""
        self.window.mainloop()

if __name__ == '__main__':
    agent = DesktopAgent()
    agent.run()

