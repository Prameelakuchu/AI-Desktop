"""Feedback utilities for the AI Desktop Agent."""
from dataclasses import dataclass, field
import datetime

@dataclass
class CommandResult:
    """Represents the result of an executed command."""
    success: bool
    message: str
    intent: str = ""
    confidence: float = 0.0
    details: dict = field(default_factory=dict)

def format_success(message: str, intent: str = "", **details) -> CommandResult:
    """Format a successful command result."""
    return CommandResult(success=True, message=message, intent=intent, details=details)

def format_error(message: str, intent: str = "", **details) -> CommandResult:
    """Format an error command result."""
    return CommandResult(success=False, message=message, intent=intent, details=details)

def format_timestamp() -> str:
    """Get the current timestamp formatted as HH:MM:SS."""
    return datetime.datetime.now().strftime("%H:%M:%S")
