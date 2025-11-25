"""Hotkey manager - handles global hotkeys."""
import keyboard
from typing import Dict, Callable, Optional


class HotkeyManager:
    """Manages global hotkey registration and handling."""
    
    def __init__(self):
        self.hotkeys: Dict[str, str] = {}
        self.callbacks: Dict[str, Callable] = {}
        self.is_active = False
    
    def register_hotkey(self, action: str, key: str, callback: Callable):
        """Register a hotkey for an action."""
        # Unregister old hotkey if exists
        if action in self.hotkeys:
            try:
                keyboard.remove_hotkey(self.hotkeys[action])
            except:
                pass
        
        self.hotkeys[action] = key.lower()
        self.callbacks[action] = callback
        
        # Register hotkey with keyboard library
        if self.is_active:
            try:
                keyboard.add_hotkey(key, callback, suppress=False)
            except Exception as e:
                print(f"Error registering hotkey {key}: {e}")
    
    def start_listening(self):
        """Start listening for hotkeys."""
        if self.is_active:
            return
        
        self.is_active = True
        
        # Register all existing hotkeys
        for action, key in self.hotkeys.items():
            callback = self.callbacks.get(action)
            if callback:
                try:
                    keyboard.add_hotkey(key, callback, suppress=False)
                except Exception as e:
                    print(f"Error registering hotkey {key}: {e}")
    
    def stop_listening(self):
        """Stop listening for hotkeys."""
        self.is_active = False
        
        # Unregister all hotkeys
        for key in self.hotkeys.values():
            try:
                keyboard.remove_hotkey(key)
            except:
                pass
    
    def update_hotkeys(self, hotkeys: Dict[str, str], callbacks: Dict[str, Callable]):
        """Update all hotkeys at once."""
        # Stop listening temporarily
        was_active = self.is_active
        if was_active:
            self.stop_listening()
        
        # Clear existing
        self.hotkeys.clear()
        self.callbacks.clear()
        
        # Set new ones
        for action, key in hotkeys.items():
            callback = callbacks.get(action)
            if callback:
                self.hotkeys[action] = key.lower()
                self.callbacks[action] = callback
        
        # Restart if was active
        if was_active:
            self.start_listening()

