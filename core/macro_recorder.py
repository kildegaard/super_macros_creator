"""Macro recorder - captures mouse and keyboard actions."""
import time
import threading
from typing import List, Dict, Any, Callable, Optional
from pynput import mouse, keyboard
from pynput.mouse import Button, Listener as MouseListener
from pynput.keyboard import Key, Listener as KeyboardListener
import pyperclip


class MacroRecorder:
    """Records mouse and keyboard actions for macro creation."""
    
    def __init__(self):
        self.is_recording = False
        self.actions: List[Dict[str, Any]] = []
        self.start_time: Optional[float] = None
        self.mouse_listener: Optional[MouseListener] = None
        self.keyboard_listener: Optional[KeyboardListener] = None
        self.on_action_callback: Optional[Callable] = None
        self.last_clipboard_content = ""
        self.last_mouse_pos = None
        self.pressed_keys = set()
    
    def set_action_callback(self, callback: Callable):
        """Set callback function to be called when an action is recorded."""
        self.on_action_callback = callback
    
    def start_recording(self):
        """Start recording mouse and keyboard actions."""
        if self.is_recording:
            return
        
        self.is_recording = True
        self.actions = []
        self.start_time = time.time()
        self.last_clipboard_content = pyperclip.paste()
        self.last_mouse_pos = None
        
        # Start mouse listener
        self.mouse_listener = MouseListener(
            on_move=self._on_mouse_move,
            on_click=self._on_mouse_click,
            on_scroll=self._on_mouse_scroll
        )
        self.mouse_listener.start()
        
        # Start keyboard listener
        self.keyboard_listener = KeyboardListener(
            on_press=self._on_key_press,
            on_release=self._on_key_release
        )
        self.keyboard_listener.start()
        
        # Start clipboard monitoring thread
        self.clipboard_thread = threading.Thread(target=self._monitor_clipboard, daemon=True)
        self.clipboard_thread.start()
    
    def stop_recording(self) -> List[Dict[str, Any]]:
        """Stop recording and return recorded actions."""
        if not self.is_recording:
            return []
        
        self.is_recording = False
        
        if self.mouse_listener:
            self.mouse_listener.stop()
            self.mouse_listener = None
        
        if self.keyboard_listener:
            self.keyboard_listener.stop()
            self.keyboard_listener = None
        
        return self.actions.copy()
    
    def _get_timestamp(self) -> float:
        """Get timestamp relative to recording start."""
        if self.start_time is None:
            return 0.0
        return time.time() - self.start_time
    
    def _on_mouse_move(self, x, y):
        """Handle mouse movement."""
        if not self.is_recording:
            return
        
        timestamp = self._get_timestamp()
        action = {
            'type': 'mouse_move',
            'x': x,
            'y': y,
            'timestamp': timestamp
        }
        self.actions.append(action)
        self.last_mouse_pos = (x, y)
        
        if self.on_action_callback:
            self.on_action_callback(action)
    
    def _on_mouse_click(self, x, y, button, pressed):
        """Handle mouse click."""
        if not self.is_recording or not pressed:
            return
        
        timestamp = self._get_timestamp()
        button_name = 'left' if button == Button.left else 'right' if button == Button.right else 'middle'
        
        action = {
            'type': 'click',
            'x': x,
            'y': y,
            'button': button_name,
            'timestamp': timestamp
        }
        self.actions.append(action)
        self.last_mouse_pos = (x, y)
        
        if self.on_action_callback:
            self.on_action_callback(action)
    
    def _on_mouse_scroll(self, x, y, dx, dy):
        """Handle mouse scroll."""
        if not self.is_recording:
            return
        
        timestamp = self._get_timestamp()
        action = {
            'type': 'scroll',
            'x': x,
            'y': y,
            'dx': dx,
            'dy': dy,
            'timestamp': timestamp
        }
        self.actions.append(action)
        
        if self.on_action_callback:
            self.on_action_callback(action)
    
    def _on_key_press(self, key):
        """Handle key press."""
        if not self.is_recording:
            return
        
        try:
            # Track pressed keys
            if hasattr(key, 'char') and key.char:
                self.pressed_keys.add(key.char.lower())
            elif hasattr(key, 'name'):
                self.pressed_keys.add(key.name.lower())
            
            # Check for Ctrl+C (copy) or Ctrl+V (paste)
            ctrl_pressed = 'ctrl' in self.pressed_keys or 'ctrl_l' in self.pressed_keys or 'ctrl_r' in self.pressed_keys
            
            if ctrl_pressed:
                if hasattr(key, 'char'):
                    if key.char == 'c':
                        timestamp = self._get_timestamp()
                        action = {
                            'type': 'copy',
                            'timestamp': timestamp
                        }
                        self.actions.append(action)
                        if self.on_action_callback:
                            self.on_action_callback(action)
                    elif key.char == 'v':
                        timestamp = self._get_timestamp()
                        action = {
                            'type': 'paste',
                            'timestamp': timestamp
                        }
                        self.actions.append(action)
                        if self.on_action_callback:
                            self.on_action_callback(action)
        except AttributeError:
            pass
    
    def _on_key_release(self, key):
        """Handle key release."""
        if not self.is_recording:
            return
        
        try:
            # Remove from pressed keys
            if hasattr(key, 'char') and key.char:
                self.pressed_keys.discard(key.char.lower())
            elif hasattr(key, 'name'):
                self.pressed_keys.discard(key.name.lower())
        except AttributeError:
            pass
    
    def _monitor_clipboard(self):
        """Monitor clipboard for copy/paste actions."""
        import time
        while self.is_recording:
            try:
                current_clipboard = pyperclip.paste()
                # Only record if content changed and is not empty
                if current_clipboard != self.last_clipboard_content and current_clipboard:
                    timestamp = self._get_timestamp()
                    # Record clipboard change (could be copy or paste)
                    # We'll record it as clipboard_change and let user edit if needed
                    action = {
                        'type': 'clipboard_change',
                        'content': current_clipboard,
                        'timestamp': timestamp
                    }
                    self.actions.append(action)
                    self.last_clipboard_content = current_clipboard
                    
                    if self.on_action_callback:
                        self.on_action_callback(action)
            except Exception as e:
                # Log error but continue monitoring
                print(f"Clipboard monitoring error: {e}")
            
            time.sleep(0.1)  # Check clipboard every 100ms

