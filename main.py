"""Entry point for the calorie tracker. Run with: python main.py"""

import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from gui import CalorieTrackerApp
from storage import EntryStorage, StorageError

DATA_DIRECTORY: Path = Path(__file__).parent / "data"


def main() -> None:
    """Create the storage and window, then start the GUI loop."""
    root = tk.Tk()
    try:
        storage = EntryStorage(DATA_DIRECTORY)
    except StorageError as error:
        messagebox.showerror("Startup error", str(error))
        root.destroy()
        return
    CalorieTrackerApp(root, storage)
    root.mainloop()


if __name__ == "__main__":
    main()
