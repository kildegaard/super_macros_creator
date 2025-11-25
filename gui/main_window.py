"""Main GUI window."""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime
from typing import Optional
from models.macro import Macro
from core.macro_recorder import MacroRecorder
from core.macro_player import MacroPlayer
from core.macro_manager import MacroManager
from core.hotkey_manager import HotkeyManager
from gui.config_panel import ConfigPanel
from gui.macro_editor import MacroEditor


class MainWindow:
    """Main application window."""
    
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Macro Automation Tool")
        self.root.geometry("900x700")
        
        # Initialize core components
        self.macro_manager = MacroManager()
        self.macro_recorder = MacroRecorder()
        self.macro_player = MacroPlayer()
        self.hotkey_manager = HotkeyManager()
        
        # Set up callbacks
        self.macro_recorder.set_action_callback(self._on_action_recorded)
        self.macro_player.set_action_callback(self._on_action_played)
        
        # Current state
        self.current_macro: Optional[Macro] = None
        
        # Set up UI
        self._setup_ui()
        
        # Load macros and set up hotkeys
        self._refresh_macro_list()
        self._setup_hotkeys()
        self.hotkey_manager.start_listening()
    
    def _setup_ui(self):
        """Set up the main UI."""
        # Main container
        main_container = ttk.Frame(self.root, padding=10)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Left panel - Controls and Config
        left_panel = ttk.Frame(main_container)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, padx=5)
        
        # Control Panel
        control_frame = ttk.LabelFrame(left_panel, text="Control Panel", padding=10)
        control_frame.pack(fill=tk.X, pady=5)
        
        # Macro selection
        macro_select_frame = ttk.Frame(control_frame)
        macro_select_frame.pack(fill=tk.X, pady=5)
        ttk.Label(macro_select_frame, text="Select Macro:").pack(side=tk.LEFT, padx=5)
        
        self.macro_var = tk.StringVar()
        self.macro_combo = ttk.Combobox(macro_select_frame, textvariable=self.macro_var,
                                        state='readonly', width=25)
        self.macro_combo.pack(side=tk.LEFT, padx=5)
        self.macro_combo.bind('<<ComboboxSelect>>', self._on_macro_select)
        
        # Control buttons
        button_frame = ttk.Frame(control_frame)
        button_frame.pack(fill=tk.X, pady=5)
        
        self.start_btn = ttk.Button(button_frame, text="Start", command=self._start_playback)
        self.start_btn.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        self.pause_btn = ttk.Button(button_frame, text="Pause", command=self._pause_playback,
                                     state=tk.DISABLED)
        self.pause_btn.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        self.stop_btn = ttk.Button(button_frame, text="Stop", command=self._stop_playback,
                                    state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        # Configuration Panel
        self.config_panel = ConfigPanel(left_panel)
        self.config_panel.pack(fill=tk.BOTH, expand=True, pady=5)
        self.config_panel.set_record_callbacks(self._start_recording, self._stop_recording)
        
        # Macro Management
        mgmt_frame = ttk.LabelFrame(left_panel, text="Macro Management", padding=10)
        mgmt_frame.pack(fill=tk.X, pady=5)
        
        mgmt_btn_frame = ttk.Frame(mgmt_frame)
        mgmt_btn_frame.pack(fill=tk.X)
        
        ttk.Button(mgmt_btn_frame, text="Edit", command=self._edit_macro).pack(side=tk.LEFT, padx=2, fill=tk.X, expand=True)
        ttk.Button(mgmt_btn_frame, text="Rename", command=self._rename_macro).pack(side=tk.LEFT, padx=2, fill=tk.X, expand=True)
        ttk.Button(mgmt_btn_frame, text="Delete", command=self._delete_macro).pack(side=tk.LEFT, padx=2, fill=tk.X, expand=True)
        
        # Right panel - Log
        right_panel = ttk.Frame(main_container)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        log_frame = ttk.LabelFrame(right_panel, text="Log", padding=10)
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        # Log text widget with scrollbar
        log_scrollbar = ttk.Scrollbar(log_frame)
        log_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.log_text = tk.Text(log_frame, yscrollcommand=log_scrollbar.set, 
                                wrap=tk.WORD, state=tk.DISABLED, font=('Consolas', 9))
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        log_scrollbar.config(command=self.log_text.yview)
    
    def _log(self, message: str):
        """Add a log entry with timestamp."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
    
    def _refresh_macro_list(self):
        """Refresh the macro dropdown list."""
        macro_names = self.macro_manager.get_macro_names()
        self.macro_combo['values'] = macro_names
        if macro_names and not self.macro_var.get():
            self.macro_var.set(macro_names[0])
            self._on_macro_select()
    
    def _on_macro_select(self, event=None):
        """Handle macro selection."""
        macro_name = self.macro_var.get()
        if not macro_name:
            return
        
        self.current_macro = self.macro_manager.get_macro(macro_name)
        if self.current_macro:
            self.config_panel.set_config(self.current_macro.config)
            self._log(f"Selected macro: {macro_name}")
    
    def _start_recording(self):
        """Start recording macros."""
        self.macro_recorder.start_recording()
        self._log("Started recording macros...")
    
    def _stop_recording(self):
        """Stop recording and save macro."""
        actions = self.macro_recorder.stop_recording()
        
        if not actions:
            self._log("No actions recorded.")
            return
        
        # Get macro name
        macro_name = self.config_panel.get_macro_name()
        if not macro_name:
            macro_name = simpledialog.askstring("Macro Name", "Enter macro name:")
            if not macro_name:
                self._log("Recording cancelled - no name provided.")
                return
        
        # Check if macro exists
        if self.macro_manager.get_macro(macro_name):
            if not messagebox.askyesno("Overwrite?", f"Macro '{macro_name}' already exists. Overwrite?"):
                return
        
        # Create macro
        config = self.config_panel.get_config()
        macro = Macro(name=macro_name, actions=actions, config=config)
        
        # Save macro
        if self.macro_manager.create_macro(macro):
            self._log(f"Macro '{macro_name}' saved with {len(actions)} actions.")
            self._refresh_macro_list()
            self.macro_var.set(macro_name)
            self._on_macro_select()
        else:
            self._log(f"Failed to save macro '{macro_name}'.")
    
    def _start_playback(self):
        """Start playing the selected macro."""
        if not self.current_macro:
            messagebox.showwarning("No Macro", "Please select a macro first.")
            return
        
        # Update macro config from UI
        self.current_macro.config = self.config_panel.get_config()
        self.macro_manager.update_macro(self.current_macro.name, self.current_macro)
        
        self.macro_player.start_playing(self.current_macro)
        self.start_btn.config(state=tk.DISABLED)
        self.pause_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.NORMAL)
        self._log(f"Started playing macro: {self.current_macro.name}")
    
    def _pause_playback(self):
        """Pause macro playback."""
        if self.macro_player.is_paused:
            self.macro_player.resume()
            self.pause_btn.config(text="Pause")
            self._log("Resumed playback")
        else:
            self.macro_player.pause()
            self.pause_btn.config(text="Resume")
            self._log("Paused playback")
    
    def _stop_playback(self):
        """Stop macro playback."""
        self.macro_player.stop()
        self.start_btn.config(state=tk.NORMAL)
        self.pause_btn.config(state=tk.DISABLED, text="Pause")
        self.stop_btn.config(state=tk.DISABLED)
        self._log("Stopped playback")
    
    def _edit_macro(self):
        """Open macro editor."""
        if not self.current_macro:
            messagebox.showwarning("No Macro", "Please select a macro first.")
            return
        
        def on_save(macro: Macro):
            self.macro_manager.update_macro(macro.name, macro)
            self._refresh_macro_list()
            self._log(f"Macro '{macro.name}' updated.")
        
        editor = MacroEditor(self.root, self.current_macro, on_save)
        editor.grab_set()  # Make modal
    
    def _rename_macro(self):
        """Rename the selected macro."""
        if not self.current_macro:
            messagebox.showwarning("No Macro", "Please select a macro first.")
            return
        
        new_name = simpledialog.askstring("Rename Macro", "Enter new name:",
                                          initialvalue=self.current_macro.name)
        if new_name and new_name != self.current_macro.name:
            if self.macro_manager.rename_macro(self.current_macro.name, new_name):
                self._log(f"Renamed macro to '{new_name}'")
                self._refresh_macro_list()
                self.macro_var.set(new_name)
                self._on_macro_select()
            else:
                messagebox.showerror("Error", "Failed to rename macro. Name may already exist.")
    
    def _delete_macro(self):
        """Delete the selected macro."""
        if not self.current_macro:
            messagebox.showwarning("No Macro", "Please select a macro first.")
            return
        
        if messagebox.askyesno("Confirm Delete", f"Delete macro '{self.current_macro.name}'?"):
            if self.macro_manager.delete_macro(self.current_macro.name):
                self._log(f"Deleted macro: {self.current_macro.name}")
                self.current_macro = None
                self._refresh_macro_list()
            else:
                messagebox.showerror("Error", "Failed to delete macro.")
    
    def _setup_hotkeys(self):
        """Set up global hotkeys."""
        def start_callback():
            self.root.after(0, self._start_playback)
        
        def pause_callback():
            self.root.after(0, self._pause_playback)
        
        def stop_callback():
            self.root.after(0, self._stop_playback)
        
        # Get default hotkeys from config or use defaults
        hotkeys = {
            'start': 'f9',
            'pause': 'f10',
            'stop': 'f11'
        }
        
        callbacks = {
            'start': start_callback,
            'pause': pause_callback,
            'stop': stop_callback
        }
        
        self.hotkey_manager.update_hotkeys(hotkeys, callbacks)
    
    def _on_action_recorded(self, action: dict):
        """Callback when an action is recorded."""
        action_type = action.get('type', 'unknown')
        self._log(f"Recorded: {action_type}")
    
    def _on_action_played(self, action: dict):
        """Callback when an action is played."""
        action_type = action.get('type', 'unknown')
        self._log(f"Playing: {action_type}")
    
    def on_closing(self):
        """Handle window closing."""
        self.hotkey_manager.stop_listening()
        self.macro_recorder.stop_recording()
        self.macro_player.stop()
        self.root.destroy()

