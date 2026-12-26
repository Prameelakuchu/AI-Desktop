from typing import Optional, Dict, Any
import logging

from utils.feedback import CommandResult

try:
    from config import settings
except ImportError:
    class DummySettings:
        SENSITIVE_ACTIONS = {'SHUTDOWN', 'RESTART', 'LOG_OFF'}
    settings = DummySettings()

logger = logging.getLogger(__name__)

# Try importing action modules
try:
    from actions import app_manager, window_manager, browser_controller, file_navigator, system_controller
    _MODULES_LOADED = True
except ImportError:
    _MODULES_LOADED = False
    logger.warning("Action modules could not be imported. Router will fail to execute actions.")

class CommandRouter:
    """Routes parsed intents to appropriate action modules with a confirmation gate for sensitive actions."""

    def __init__(self):
        """Initializes the router and loads action modules."""
        self._sensitive_actions = getattr(settings, 'SENSITIVE_ACTIONS', ['SHUTDOWN', 'RESTART', 'LOG_OFF'])
        self._pending_confirmation: Optional[Dict[str, Any]] = None
        
        if _MODULES_LOADED:
            self.app_manager = app_manager
            self.window_manager = window_manager
            self.browser_controller = browser_controller
            self.file_navigator = file_navigator
            self.system_controller = system_controller
        else:
            self.app_manager = None
            self.window_manager = None
            self.browser_controller = None
            self.file_navigator = None
            self.system_controller = None

    def route(self, parsed: Dict[str, Any]) -> CommandResult:
        """
        Routes the parsed command to the appropriate module.
        Checks for sensitive actions and prompts for confirmation if needed.
        
        Args:
            parsed (Dict): Parsed data from the IntentEngine.
            
        Returns:
            CommandResult: Result of the routing/execution.
        """
        intent = parsed.get('intent')
        entity = parsed.get('entity')
        
        if intent in self._sensitive_actions:
            self._pending_confirmation = parsed
            return CommandResult(
                success=True, 
                message=f'Are you sure you want to {intent.lower().replace("_", " ")}? Type "yes" to confirm or "no" to cancel.'
            )
            
        return self._execute(parsed)

    def _execute(self, parsed: Dict[str, Any]) -> CommandResult:
        """Internal method to execute a command after confirmation or if non-sensitive."""
        intent = parsed.get('intent')
        entity = parsed.get('entity')
        engine = parsed.get('engine')

        if not _MODULES_LOADED:
            return CommandResult(False, "Action modules are not loaded.")

        try:
            if intent == 'OPEN_APP':
                return self.app_manager.launch_app(entity)
            elif intent == 'CLOSE_WINDOW':
                return self.window_manager.close_window(entity)
            elif intent == 'MINIMIZE_ALL':
                return self.window_manager.minimize_all_windows()
            elif intent == 'MAXIMIZE_WINDOW':
                return self.window_manager.maximize_window(entity)
            elif intent == 'MINIMIZE_WINDOW':
                return self.window_manager.minimize_window(entity)
            elif intent == 'SWITCH_WINDOW':
                return self.window_manager.switch_to_window(entity)
            elif intent == 'SEARCH_WEB':
                return self.browser_controller.search_web(entity, engine=engine)
            elif intent == 'OPEN_URL':
                return self.browser_controller.open_url(entity)
            elif intent == 'OPEN_FOLDER':
                return self.file_navigator.open_folder(entity)
            elif intent == 'LOCK_SCREEN':
                return self.system_controller.lock_screen()
            elif intent == 'VOLUME_UP':
                return self.system_controller.volume_up()
            elif intent == 'VOLUME_DOWN':
                return self.system_controller.volume_down()
            elif intent == 'VOLUME_MUTE':
                return self.system_controller.volume_mute()
            elif intent == 'SCREENSHOT':
                return self.system_controller.take_screenshot()
            elif intent == 'LIST_WINDOWS':
                return self.window_manager.list_windows()
            elif intent == 'SHUTDOWN':
                return self.system_controller.shutdown_computer()
            elif intent == 'RESTART':
                return self.system_controller.restart_computer()
            elif intent == 'LOG_OFF':
                return self.system_controller.log_off()
            elif intent == 'UNKNOWN':
                return CommandResult(False, f"I didn't understand that command. Try something like 'open calculator' or 'search for Python tutorials'.")
            else:
                return CommandResult(False, f"Unhandled intent: {intent}")
        except Exception as e:
            return CommandResult(False, f"Error executing {intent}: {str(e)}")

    @property
    def has_pending_confirmation(self) -> bool:
        """Returns True if there is a command waiting for confirmation."""
        return self._pending_confirmation is not None

    def confirm(self, user_response: str) -> CommandResult:
        """
        Processes user response for a pending confirmation.
        
        Args:
            user_response (str): The user's response to the confirmation prompt.
            
        Returns:
            CommandResult: Result of the execution or cancellation.
        """
        if not self._pending_confirmation:
            return CommandResult(False, "No command pending confirmation.")
            
        response = user_response.strip().lower()
        if response in ['yes', 'y', 'confirm']:
            command = self._pending_confirmation
            self._pending_confirmation = None
            return self._execute(command)
        elif response in ['no', 'n', 'cancel']:
            self._pending_confirmation = None
            return CommandResult(True, "Command cancelled.")
        else:
            return CommandResult(False, "Please answer 'yes' or 'no'.")
