# Macro Automation Tool - Implementation Plan

## Technology Stack

- **Python** with `tkinter` for GUI
- **pynput** for mouse/keyboard recording and control
- **keyboard** library for global hotkeys
- **json** for macro storage
- **threading** for non-blocking macro execution
- **datetime** for timestamps

## Project Structure

```
feather_macro_for_load_data/
├── main.py                 # Entry point and main application
├── gui/
│   ├── __init__.py
│   ├── main_window.py      # Main GUI window with all sections
│   ├── macro_editor.py     # Visual timeline editor component
│   └── config_panel.py     # Configuration panel component
├── core/
│   ├── __init__.py
│   ├── macro_recorder.py   # Records mouse/keyboard actions
│   ├── macro_player.py     # Plays back recorded macros
│   ├── macro_manager.py    # CRUD operations for macros
│   └── hotkey_manager.py   # Global hotkey handling
├── models/
│   ├── __init__.py
│   └── macro.py            # Macro data model
├── data/
│   └── macros.json         # JSON storage for macros
└── requirements.txt
```

## Implementation Details

### 1. Data Model (`models/macro.py`)

- `Macro` class with:
  - `name`: string
  - `actions`: list of action dictionaries
  - `config`: dict with `loop_count`, `time_limit_minutes`, etc.
- Action types: `click`, `copy`, `paste`, `wait`, `mouse_move`
- Each action stores: type, coordinates (if applicable), timestamp, duration

### 2. Macro Recorder (`core/macro_recorder.py`)

- Use `pynput` listeners to capture:
  - Mouse movements (all movements)
  - Mouse clicks (position, button)
  - Keyboard events (Ctrl+C for copy, Ctrl+V for paste)
  - Text selection (via clipboard monitoring)
- Store actions with timestamps relative to recording start
- Thread-safe recording state management

### 3. Macro Player (`core/macro_player.py`)

- Execute actions sequentially with proper timing
- Support loop_count and time_limit_minutes
- Thread-based execution with pause/resume/stop controls
- Emit events for logging

### 4. Macro Manager (`core/macro_manager.py`)

- Load/save macros from `data/macros.json`
- CRUD operations: create, read, update, delete, rename
- Validation and error handling

### 5. Hotkey Manager (`core/hotkey_manager.py`)

- Register global hotkeys using `keyboard` library
- Default: F9 (Start), F10 (Pause), F11 (Stop) - configurable
- Thread-safe hotkey handling

### 6. Main GUI (`gui/main_window.py`)

Three main sections:

- **Control Panel**: Start/Pause/Stop buttons, macro selection dropdown
- **Configuration Panel**: 
  - Macro name input
  - Loop count / Time limit settings
  - Hotkey configuration
  - Record buttons (Start/Stop saving)
- **Log Panel**: Scrolled text widget with timestamped entries
- **Macro List**: Listbox showing all saved macros with Edit/Delete/Rename buttons

### 7. Visual Timeline Editor (`gui/macro_editor.py`)

- Timeline view showing all actions in sequence
- Each action as a draggable item
- Edit action properties (coordinates, wait time, etc.)
- Add/remove/reorder actions
- Visual indicators for action types

### 8. Main Entry Point (`main.py`)

- Initialize application
- Set up GUI
- Start hotkey listeners
- Handle application lifecycle

## Key Features Implementation

### Recording Flow

1. User clicks "Start saving macros"
2. Recorder starts capturing all events
3. User performs actions
4. User clicks "Stop saving macros"
5. Prompt for macro name
6. Save to JSON

### Playback Flow

1. User selects macro from dropdown
2. Configures loops/time limit
3. Clicks Start (or uses hotkey)
4. Player executes actions with timing
5. Logs each action in real-time
6. Can pause/stop at any time

### Visual Editor Flow

1. User selects macro and clicks "Edit"
2. Timeline opens showing all actions
3. User can drag to reorder, click to edit properties
4. Save changes back to macro

## Libraries to Install

- `pynput` - mouse/keyboard control and recording
- `keyboard` - global hotkey support
- `pyperclip` - clipboard monitoring for copy/paste detection

## Future Standalone Build

- Use `PyInstaller` to create `.exe` with all dependencies bundled