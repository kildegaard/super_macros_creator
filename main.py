"""Main entry point for the Macro Automation Tool."""
import tkinter as tk
from gui.main_window import MainWindow


def main():
    """Initialize and run the application."""
    root = tk.Tk()
    app = MainWindow(root)
    
    # Handle window closing
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    
    # Run the application
    root.mainloop()


if __name__ == "__main__":
    main()

