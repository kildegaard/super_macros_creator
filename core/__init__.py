"""Core functionality for macro automation."""
from .macro_recorder import MacroRecorder
from .macro_player import MacroPlayer
from .macro_manager import MacroManager
from .hotkey_manager import HotkeyManager

__all__ = ['MacroRecorder', 'MacroPlayer', 'MacroManager', 'HotkeyManager']

