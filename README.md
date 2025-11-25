# Macro Automation Tool

A Python-based macro automation tool with a simple GUI for recording, editing, and playing back mouse and keyboard actions.

## Features

- **Macro Recording**: Record all mouse movements, clicks, keyboard actions, and clipboard operations
- **Visual Timeline Editor**: Edit macros with a drag-and-drop timeline interface
- **Playback Controls**: Start, pause, and stop macro execution
- **Configuration Options**: Set loop count, time limits, and custom hotkeys
- **Real-time Logging**: View all actions with timestamps in real-time
- **Global Hotkeys**: Control playback with global keyboard shortcuts (default: F9/F10/F11)

## Installation

1. Install Python 3.7 or higher
2. Install required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the application:
```bash
python main.py
```

2. **Recording a Macro**:
   - Enter a macro name in the "Macro Name" field
   - Click "Start Saving Macros"
   - Perform your actions (move mouse, click, copy, paste, etc.)
   - Click "Stop Saving Macros"
   - The macro will be saved automatically

3. **Playing a Macro**:
   - Select a macro from the dropdown
   - Configure loop count or time limit (optional)
   - Click "Start" or press F9
   - Use "Pause" (F10) or "Stop" (F11) as needed

4. **Editing a Macro**:
   - Select a macro from the dropdown
   - Click "Edit" to open the visual timeline editor
   - Modify actions, reorder them, or add/remove actions
   - Click "Save" to apply changes

5. **Managing Macros**:
   - Use "Rename" to rename a macro
   - Use "Delete" to remove a macro

## Hotkeys

- **F9**: Start playback
- **F10**: Pause/Resume playback
- **F11**: Stop playback

Hotkeys can be customized in the Configuration Panel.

## Project Structure

```
feather_macro_for_load_data/
├── main.py                 # Entry point
├── models/                 # Data models
│   └── macro.py
├── core/                   # Core functionality
│   ├── macro_recorder.py
│   ├── macro_player.py
│   ├── macro_manager.py
│   └── hotkey_manager.py
├── gui/                    # GUI components
│   ├── main_window.py
│   ├── macro_editor.py
│   └── config_panel.py
├── data/                   # Macro storage (auto-created)
│   └── macros.json
└── requirements.txt
```

## Notes

- Macros are stored in `data/macros.json` (created automatically on first use)
- The application requires administrator privileges for global hotkeys on Windows
- Clipboard operations are detected via monitoring, which may have slight delays
- Mouse movements are recorded continuously during recording
- All timestamps are relative to the recording start time

## Future Enhancements

- Standalone executable build with PyInstaller
- Additional action types
- Macro templates
- Import/export functionality

