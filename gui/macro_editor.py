"""Visual timeline editor for macros."""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from typing import List, Dict, Any, Optional, Callable
from models.macro import Macro


class MacroEditor(tk.Toplevel):
    """Visual timeline editor window for editing macros."""
    
    def __init__(self, parent, macro: Macro, on_save: Optional[Callable[[Macro], None]] = None):
        super().__init__(parent)
        self.macro = macro
        self.on_save = on_save
        self.selected_action_index: Optional[int] = None
        self._setup_ui()
        self._load_macro()
    
    def _setup_ui(self):
        """Set up the editor UI."""
        self.title(f"Edit Macro: {self.macro.name}")
        self.geometry("800x600")
        
        # Top toolbar
        toolbar = ttk.Frame(self)
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(toolbar, text="Add Action", command=self._add_action).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Delete Selected", command=self._delete_selected).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Move Up", command=self._move_up).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Move Down", command=self._move_down).pack(side=tk.LEFT, padx=2)
        
        # Main content area
        content_frame = ttk.Frame(self)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Timeline view (left side)
        timeline_frame = ttk.LabelFrame(content_frame, text="Timeline", padding=10)
        timeline_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        # Scrollable listbox for timeline
        scrollbar = ttk.Scrollbar(timeline_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.timeline_listbox = tk.Listbox(timeline_frame, yscrollcommand=scrollbar.set, selectmode=tk.SINGLE)
        self.timeline_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.timeline_listbox.bind('<<ListboxSelect>>', self._on_action_select)
        scrollbar.config(command=self.timeline_listbox.yview)
        
        # Action editor (right side)
        editor_frame = ttk.LabelFrame(content_frame, text="Action Editor", padding=10)
        editor_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=5)
        
        self.editor_widgets = {}
        
        # Action type
        type_frame = ttk.Frame(editor_frame)
        type_frame.pack(fill=tk.X, pady=5)
        ttk.Label(type_frame, text="Type:").pack(side=tk.LEFT)
        self.type_var = tk.StringVar()
        type_combo = ttk.Combobox(type_frame, textvariable=self.type_var, 
                                  values=['click', 'mouse_move', 'scroll', 'copy', 'paste', 'clipboard_change', 'wait'],
                                  state='readonly', width=20)
        type_combo.pack(side=tk.LEFT, padx=5)
        type_combo.bind('<<ComboboxSelected>>', self._on_type_change)
        self.editor_widgets['type'] = type_combo
        
        # Timestamp
        time_frame = ttk.Frame(editor_frame)
        time_frame.pack(fill=tk.X, pady=5)
        ttk.Label(time_frame, text="Timestamp (s):").pack(side=tk.LEFT)
        self.timestamp_var = tk.StringVar()
        timestamp_entry = ttk.Entry(time_frame, textvariable=self.timestamp_var, width=20)
        timestamp_entry.pack(side=tk.LEFT, padx=5)
        self.editor_widgets['timestamp'] = timestamp_entry
        
        # Dynamic fields frame
        self.dynamic_frame = ttk.Frame(editor_frame)
        self.dynamic_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Save button
        button_frame = ttk.Frame(self)
        button_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(button_frame, text="Save", command=self._save_macro).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=self.destroy).pack(side=tk.RIGHT, padx=5)
    
    def _load_macro(self):
        """Load macro actions into timeline."""
        self.timeline_listbox.delete(0, tk.END)
        for i, action in enumerate(self.macro.actions):
            action_str = self._format_action(action)
            self.timeline_listbox.insert(tk.END, action_str)
    
    def _format_action(self, action: Dict[str, Any]) -> str:
        """Format action for display in timeline."""
        action_type = action.get('type', 'unknown')
        timestamp = action.get('timestamp', 0)
        
        if action_type == 'click':
            x = action.get('x', 0)
            y = action.get('y', 0)
            button = action.get('button', 'left')
            return f"[{timestamp:.2f}s] Click {button} at ({x}, {y})"
        elif action_type == 'mouse_move':
            x = action.get('x', 0)
            y = action.get('y', 0)
            return f"[{timestamp:.2f}s] Move to ({x}, {y})"
        elif action_type == 'scroll':
            dx = action.get('dx', 0)
            dy = action.get('dy', 0)
            return f"[{timestamp:.2f}s] Scroll ({dx}, {dy})"
        elif action_type == 'copy':
            return f"[{timestamp:.2f}s] Copy"
        elif action_type == 'paste':
            return f"[{timestamp:.2f}s] Paste"
        elif action_type == 'clipboard_change':
            content = action.get('content', '')[:30]
            return f"[{timestamp:.2f}s] Clipboard: {content}..."
        elif action_type == 'wait':
            duration = action.get('duration', 0)
            return f"[{timestamp:.2f}s] Wait {duration}s"
        else:
            return f"[{timestamp:.2f}s] {action_type}"
    
    def _on_action_select(self, event):
        """Handle action selection in timeline."""
        selection = self.timeline_listbox.curselection()
        if not selection:
            self.selected_action_index = None
            return
        
        self.selected_action_index = selection[0]
        self._load_action_editor(self.macro.actions[self.selected_action_index])
    
    def _load_action_editor(self, action: Dict[str, Any]):
        """Load action data into editor."""
        # Clear dynamic frame
        for widget in self.dynamic_frame.winfo_children():
            widget.destroy()
        
        # Set type and timestamp
        self.type_var.set(action.get('type', ''))
        self.timestamp_var.set(str(action.get('timestamp', 0)))
        
        # Add type-specific fields
        self._add_type_fields(action)
    
    def _add_type_fields(self, action: Dict[str, Any]):
        """Add fields specific to action type."""
        action_type = action.get('type', '')
        
        if action_type == 'click':
            self._add_coord_fields(action, ['x', 'y'])
            self._add_choice_field('button', ['left', 'right', 'middle'], action.get('button', 'left'))
        elif action_type == 'mouse_move':
            self._add_coord_fields(action, ['x', 'y'])
        elif action_type == 'scroll':
            self._add_coord_fields(action, ['x', 'y'])
            self._add_number_field('dx', action.get('dx', 0))
            self._add_number_field('dy', action.get('dy', 0))
        elif action_type == 'copy':
            # Copy action has no additional fields
            pass
        elif action_type == 'paste':
            # Paste action has no additional fields
            pass
        elif action_type == 'clipboard_change':
            self._add_text_field('content', action.get('content', ''))
        elif action_type == 'wait':
            self._add_number_field('duration', action.get('duration', 0))
    
    def _add_coord_fields(self, action: Dict[str, Any], fields: List[str]):
        """Add coordinate fields."""
        for field in fields:
            frame = ttk.Frame(self.dynamic_frame)
            frame.pack(fill=tk.X, pady=2)
            ttk.Label(frame, text=f"{field.upper()}:").pack(side=tk.LEFT)
            var = tk.StringVar(value=str(action.get(field, 0)))
            entry = ttk.Entry(frame, textvariable=var, width=15)
            entry.pack(side=tk.LEFT, padx=5)
            self.editor_widgets[field] = (var, entry)
    
    def _add_number_field(self, field: str, value: Any):
        """Add number field."""
        frame = ttk.Frame(self.dynamic_frame)
        frame.pack(fill=tk.X, pady=2)
        ttk.Label(frame, text=f"{field.capitalize()}:").pack(side=tk.LEFT)
        var = tk.StringVar(value=str(value))
        entry = ttk.Entry(frame, textvariable=var, width=15)
        entry.pack(side=tk.LEFT, padx=5)
        self.editor_widgets[field] = (var, entry)
    
    def _add_text_field(self, field: str, value: str):
        """Add text field."""
        frame = ttk.Frame(self.dynamic_frame)
        frame.pack(fill=tk.X, pady=2)
        ttk.Label(frame, text=f"{field.capitalize()}:").pack(side=tk.LEFT)
        var = tk.StringVar(value=value)
        entry = ttk.Entry(frame, textvariable=var, width=30)
        entry.pack(side=tk.LEFT, padx=5)
        self.editor_widgets[field] = (var, entry)
    
    def _add_choice_field(self, field: str, choices: List[str], value: str):
        """Add choice field."""
        frame = ttk.Frame(self.dynamic_frame)
        frame.pack(fill=tk.X, pady=2)
        ttk.Label(frame, text=f"{field.capitalize()}:").pack(side=tk.LEFT)
        var = tk.StringVar(value=value)
        combo = ttk.Combobox(frame, textvariable=var, values=choices, state='readonly', width=15)
        combo.pack(side=tk.LEFT, padx=5)
        self.editor_widgets[field] = (var, combo)
    
    def _on_type_change(self, event=None):
        """Handle action type change."""
        if self.selected_action_index is not None:
            action = self.macro.actions[self.selected_action_index]
            action['type'] = self.type_var.get()
            self._add_type_fields(action)
    
    def _add_action(self):
        """Add a new action."""
        action = {
            'type': 'wait',
            'timestamp': 0.0,
            'duration': 1.0
        }
        self.macro.actions.append(action)
        self._load_macro()
        # Select the new action
        self.timeline_listbox.selection_set(len(self.macro.actions) - 1)
        self._on_action_select(None)
    
    def _delete_selected(self):
        """Delete selected action."""
        if self.selected_action_index is None:
            return
        
        if messagebox.askyesno("Confirm", "Delete selected action?"):
            del self.macro.actions[self.selected_action_index]
            self.selected_action_index = None
            self._load_macro()
    
    def _move_up(self):
        """Move selected action up."""
        if self.selected_action_index is None or self.selected_action_index == 0:
            return
        
        idx = self.selected_action_index
        self.macro.actions[idx], self.macro.actions[idx - 1] = \
            self.macro.actions[idx - 1], self.macro.actions[idx]
        self.selected_action_index = idx - 1
        self._load_macro()
        self.timeline_listbox.selection_set(self.selected_action_index)
    
    def _move_down(self):
        """Move selected action down."""
        if self.selected_action_index is None or \
           self.selected_action_index >= len(self.macro.actions) - 1:
            return
        
        idx = self.selected_action_index
        self.macro.actions[idx], self.macro.actions[idx + 1] = \
            self.macro.actions[idx + 1], self.macro.actions[idx]
        self.selected_action_index = idx + 1
        self._load_macro()
        self.timeline_listbox.selection_set(self.selected_action_index)
    
    def _save_macro(self):
        """Save edited macro."""
        # Save current action if selected
        if self.selected_action_index is not None:
            self._save_current_action()
        
        if self.on_save:
            self.on_save(self.macro)
        
        messagebox.showinfo("Success", "Macro saved successfully!")
        self.destroy()
    
    def _save_current_action(self):
        """Save current action from editor."""
        if self.selected_action_index is None:
            return
        
        action = self.macro.actions[self.selected_action_index]
        action['type'] = self.type_var.get()
        
        try:
            action['timestamp'] = float(self.timestamp_var.get())
        except ValueError:
            pass
        
        # Save type-specific fields
        action_type = action['type']
        if action_type == 'click':
            if 'x' in self.editor_widgets:
                action['x'] = int(self.editor_widgets['x'][0].get())
                action['y'] = int(self.editor_widgets['y'][0].get())
            if 'button' in self.editor_widgets:
                action['button'] = self.editor_widgets['button'][0].get()
        elif action_type == 'mouse_move':
            if 'x' in self.editor_widgets:
                action['x'] = int(self.editor_widgets['x'][0].get())
                action['y'] = int(self.editor_widgets['y'][0].get())
        elif action_type == 'scroll':
            if 'x' in self.editor_widgets:
                action['x'] = int(self.editor_widgets['x'][0].get())
                action['y'] = int(self.editor_widgets['y'][0].get())
            if 'dx' in self.editor_widgets:
                action['dx'] = int(self.editor_widgets['dx'][0].get())
            if 'dy' in self.editor_widgets:
                action['dy'] = int(self.editor_widgets['dy'][0].get())
        elif action_type in ['copy', 'paste']:
            # Copy and paste actions have no additional fields
            pass
        elif action_type == 'clipboard_change':
            if 'content' in self.editor_widgets:
                action['content'] = self.editor_widgets['content'][0].get()
        elif action_type == 'wait':
            if 'duration' in self.editor_widgets:
                action['duration'] = float(self.editor_widgets['duration'][0].get())

