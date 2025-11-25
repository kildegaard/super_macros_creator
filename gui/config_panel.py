"""Configuration panel component."""
import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional


class ConfigPanel(ttk.Frame):
    """Configuration panel for macro settings."""
    
    def __init__(self, parent, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.on_record_start: Optional[Callable] = None
        self.on_record_stop: Optional[Callable] = None
        self._setup_ui()
    
    def _setup_ui(self):
        """Set up the configuration UI."""
        # Macro name section
        name_frame = ttk.LabelFrame(self, text="Macro Name", padding=10)
        name_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.name_var = tk.StringVar()
        name_entry = ttk.Entry(name_frame, textvariable=self.name_var, width=30)
        name_entry.pack(fill=tk.X)
        
        # Recording section
        record_frame = ttk.LabelFrame(self, text="Recording", padding=10)
        record_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.record_start_btn = ttk.Button(
            record_frame, 
            text="Start Saving Macros",
            command=self._on_record_start
        )
        self.record_start_btn.pack(side=tk.LEFT, padx=5)
        
        self.record_stop_btn = ttk.Button(
            record_frame,
            text="Stop Saving Macros",
            command=self._on_record_stop,
            state=tk.DISABLED
        )
        self.record_stop_btn.pack(side=tk.LEFT, padx=5)
        
        # Playback configuration
        playback_frame = ttk.LabelFrame(self, text="Playback Configuration", padding=10)
        playback_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Loop count
        loop_frame = ttk.Frame(playback_frame)
        loop_frame.pack(fill=tk.X, pady=2)
        ttk.Label(loop_frame, text="Loop Count:").pack(side=tk.LEFT)
        self.loop_count_var = tk.StringVar(value="1")
        loop_spin = ttk.Spinbox(loop_frame, from_=1, to=9999, textvariable=self.loop_count_var, width=10)
        loop_spin.pack(side=tk.LEFT, padx=5)
        
        # Time limit
        time_frame = ttk.Frame(playback_frame)
        time_frame.pack(fill=tk.X, pady=2)
        ttk.Label(time_frame, text="Time Limit (minutes):").pack(side=tk.LEFT)
        self.time_limit_var = tk.StringVar(value="")
        time_entry = ttk.Entry(time_frame, textvariable=self.time_limit_var, width=10)
        time_entry.pack(side=tk.LEFT, padx=5)
        
        # Hotkey configuration
        hotkey_frame = ttk.LabelFrame(self, text="Hotkeys", padding=10)
        hotkey_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.hotkey_vars = {
            'start': tk.StringVar(value="f9"),
            'pause': tk.StringVar(value="f10"),
            'stop': tk.StringVar(value="f11")
        }
        
        for action, var in self.hotkey_vars.items():
            frame = ttk.Frame(hotkey_frame)
            frame.pack(fill=tk.X, pady=2)
            ttk.Label(frame, text=f"{action.capitalize()}:").pack(side=tk.LEFT, padx=5)
            entry = ttk.Entry(frame, textvariable=var, width=15)
            entry.pack(side=tk.LEFT, padx=5)
    
    def set_record_callbacks(self, on_start: Callable, on_stop: Callable):
        """Set callbacks for record buttons."""
        self.on_record_start = on_start
        self.on_record_stop = on_stop
    
    def _on_record_start(self):
        """Handle record start button click."""
        if self.on_record_start:
            self.on_record_start()
        self.record_start_btn.config(state=tk.DISABLED)
        self.record_stop_btn.config(state=tk.NORMAL)
    
    def _on_record_stop(self):
        """Handle record stop button click."""
        if self.on_record_stop:
            self.on_record_stop()
        self.record_start_btn.config(state=tk.NORMAL)
        self.record_stop_btn.config(state=tk.DISABLED)
    
    def get_macro_name(self) -> str:
        """Get the macro name from input."""
        return self.name_var.get().strip()
    
    def set_macro_name(self, name: str):
        """Set the macro name in input."""
        self.name_var.set(name)
    
    def get_config(self) -> dict:
        """Get configuration values."""
        loop_count = self.loop_count_var.get()
        time_limit = self.time_limit_var.get()
        
        config = {
            'loop_count': int(loop_count) if loop_count.isdigit() else 1,
            'time_limit_minutes': float(time_limit) if time_limit else None,
            'hotkey_start': self.hotkey_vars['start'].get().lower(),
            'hotkey_pause': self.hotkey_vars['pause'].get().lower(),
            'hotkey_stop': self.hotkey_vars['stop'].get().lower()
        }
        return config
    
    def set_config(self, config: dict):
        """Set configuration values."""
        if 'loop_count' in config:
            self.loop_count_var.set(str(config['loop_count']))
        if 'time_limit_minutes' in config and config['time_limit_minutes']:
            self.time_limit_var.set(str(config['time_limit_minutes']))
        if 'hotkey_start' in config:
            self.hotkey_vars['start'].set(config['hotkey_start'])
        if 'hotkey_pause' in config:
            self.hotkey_vars['pause'].set(config['hotkey_pause'])
        if 'hotkey_stop' in config:
            self.hotkey_vars['stop'].set(config['hotkey_stop'])

