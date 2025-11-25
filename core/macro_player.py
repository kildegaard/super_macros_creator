"""Macro player - executes recorded macros."""
import time
import threading
from typing import List, Dict, Any, Callable, Optional
from pynput import mouse, keyboard
from pynput.mouse import Button
import pyperclip
from models.macro import Macro


class MacroPlayer:
    """Plays back recorded macros."""
    
    def __init__(self):
        self.is_playing = False
        self.is_paused = False
        self.should_stop = False
        self.current_macro: Optional[Macro] = None
        self.play_thread: Optional[threading.Thread] = None
        self.on_action_callback: Optional[Callable] = None
        self.mouse_controller = mouse.Controller()
        self.keyboard_controller = keyboard.Controller()
    
    def set_action_callback(self, callback: Callable):
        """Set callback function to be called when an action is executed."""
        self.on_action_callback = callback
    
    def start_playing(self, macro: Macro):
        """Start playing a macro."""
        if self.is_playing:
            return
        
        self.current_macro = macro
        self.is_playing = True
        self.is_paused = False
        self.should_stop = False
        
        self.play_thread = threading.Thread(target=self._play_macro, daemon=True)
        self.play_thread.start()
    
    def pause(self):
        """Pause macro playback."""
        self.is_paused = True
    
    def resume(self):
        """Resume macro playback."""
        self.is_paused = False
    
    def stop(self):
        """Stop macro playback."""
        self.should_stop = True
        self.is_paused = False
    
    def _wait_for_resume(self):
        """Wait until playback is resumed."""
        while self.is_paused and not self.should_stop:
            time.sleep(0.1)
    
    def _play_macro(self):
        """Main playback loop."""
        try:
            config = self.current_macro.config
            loop_count = config.get('loop_count', 1)
            time_limit_minutes = config.get('time_limit_minutes')
            
            start_time = time.time()
            loops_completed = 0
            
            while not self.should_stop:
                # Check time limit
                if time_limit_minutes:
                    elapsed_minutes = (time.time() - start_time) / 60
                    if elapsed_minutes >= time_limit_minutes:
                        break
                
                # Execute actions
                for action in self.current_macro.actions:
                    if self.should_stop:
                        break
                    
                    # Wait for resume if paused
                    self._wait_for_resume()
                    if self.should_stop:
                        break
                    
                    # Wait until action timestamp
                    if action != self.current_macro.actions[0]:
                        action_index = self.current_macro.actions.index(action)
                        prev_action = self.current_macro.actions[action_index - 1]
                        wait_time = action['timestamp'] - prev_action['timestamp']
                        # Ensure wait_time is non-negative and reasonable
                        if wait_time > 0 and wait_time < 3600:  # Max 1 hour wait
                            time.sleep(wait_time)
                    
                    # Execute action
                    self._execute_action(action)
                    
                    if self.on_action_callback:
                        self.on_action_callback(action)
                
                loops_completed += 1
                
                # Check loop count
                if loop_count and loops_completed >= loop_count:
                    break
                
                # Small delay between loops
                if not self.should_stop:
                    time.sleep(0.5)
        
        finally:
            self.is_playing = False
            self.is_paused = False
            self.should_stop = False
    
    def _execute_action(self, action: Dict[str, Any]):
        """Execute a single action."""
        action_type = action.get('type')
        
        if action_type == 'click':
            x = action.get('x', 0)
            y = action.get('y', 0)
            button_name = action.get('button', 'left')
            
            self.mouse_controller.position = (x, y)
            time.sleep(0.05)  # Small delay for mouse movement
            
            button = Button.left if button_name == 'left' else Button.right if button_name == 'right' else Button.middle
            self.mouse_controller.click(button, 1)
        
        elif action_type == 'mouse_move':
            x = action.get('x', 0)
            y = action.get('y', 0)
            self.mouse_controller.position = (x, y)
        
        elif action_type == 'scroll':
            x = action.get('x', 0)
            y = action.get('y', 0)
            dx = action.get('dx', 0)
            dy = action.get('dy', 0)
            
            self.mouse_controller.position = (x, y)
            time.sleep(0.05)
            self.mouse_controller.scroll(dx, dy)
        
        elif action_type == 'copy':
            # Copy action - typically just sets up for paste later
            # In practice, copy is usually detected via clipboard monitoring
            pass
        
        elif action_type == 'paste':
            # Paste action - simulate Ctrl+V
            from pynput.keyboard import Key
            self.keyboard_controller.press(Key.ctrl)
            self.keyboard_controller.press('v')
            self.keyboard_controller.release('v')
            self.keyboard_controller.release(Key.ctrl)
            time.sleep(0.1)
        
        elif action_type == 'clipboard_change':
            content = action.get('content', '')
            # Set clipboard content (for paste operations)
            if content:
                pyperclip.copy(content)
                time.sleep(0.1)
        
        elif action_type == 'wait':
            wait_time = action.get('duration', 0)
            if wait_time > 0:
                time.sleep(wait_time)

