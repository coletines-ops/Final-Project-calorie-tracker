"""Tkinter user interface for the calorie tracker."""

import tkinter as tk
from datetime import date, timedelta
from tkinter import messagebox, simpledialog, ttk

import calculations
from models import MEAL_TYPES
from storage import EntryStorage, StorageError
from validation import (DATE_FORMAT, ValidationError, validate_calories,
                        validate_date, validate_food_name, validate_goal,
                        validate_macro, validate_meal)


class CalorieTrackerApp:
    """Main window: log food, browse days, and track progress to a goal."""

    def __init__(self, root: tk.Tk, storage: EntryStorage) -> None:
        """Build the window and load today's data.

        Args:
            root: The Tk root window.
            storage: Object used to save and load data.
        """
        self.root: tk.Tk = root
        self.storage: EntryStorage = storage
        self.current_date: date = date.today()
        self.goal: int = storage.load_goal()

        self.date_text = tk.StringVar()
        self.meal_text = tk.StringVar(value=MEAL_TYPES[0])
        self.food_text = tk.StringVar()
        self.calories_text = tk.StringVar()
        self.protein_text = tk.StringVar()
        self.carbs_text = tk.StringVar()
        self.fat_text = tk.StringVar()
        self.summary_text = tk.StringVar()
        self.macro_text = tk.StringVar()

        self.root.title("Calorie Tracker")
        self.root.minsize(760, 620)
        self._build_date_bar()
        self._build_summary()
        self._build_form()
        self._build_table()
        self._build_weekly_panel()
        self.refresh()

    # ---------- layout ----------
    def _build_date_bar(self) -> None:
        """Create the date navigation row."""
        bar = ttk.Frame(self.root, padding=8)
        bar.pack(fill="x")
        ttk.Button(bar, text="< Prev", command=lambda: self.shift_day(-1)).pack(side="left")
        ttk.Entry(bar, textvariable=self.date_text, width=12,
                  justify="center").pack(side="left", padx=4)
        ttk.Button(bar, text="Go", command=self.go_to_typed_date).pack(side="left")
        ttk.Button(bar, text="Next >", command=lambda: self.shift_day(1)).pack(side="left", padx=4)
        ttk.Button(bar, text="Today", command=self.go_to_today).pack(side="left")
        ttk.Button(bar, text="Set Goal", command=self.change_goal).pack(side="right")

    def _build_summary(self) -> None:
        """Create the totals label and progress bar."""
        frame = ttk.LabelFrame(self.root, text="Daily Summary", padding=8)
        frame.pack(fill="x", padx=8, pady=4)
        self.summary_label = ttk.Label(frame, textvariable=self.summary_text,
                                       font=("TkDefaultFont", 12, "bold"))
        self.summary_label.pack(anchor="w")
        self.progress = ttk.Progressbar(frame, maximum=self.goal, length=400)
        self.progress.pack(fill="x", pady=4)
        ttk.Label(frame, textvariable=self.macro_text).pack(anchor="w")

    def _build_form(self) -> None:
        """Create the add-food form."""
        frame = ttk.LabelFrame(self.root, text="Add Food", padding=8)
        frame.pack(fill="x", padx=8, pady=4)
        fields = [
            ("Meal", None), ("Food", self.food_text), ("Calories", self.calories_text),
            ("Protein (g)", self.protein_text), ("Carbs (g)", self.carbs_text),
            ("Fat (g)", self.fat_text),
        ]
        for column, (label, variable) in enumerate(fields):
            ttk.Label(frame, text=label).grid(row=0, column=column, sticky="w", padx=3)
            if variable is None:
                widget = ttk.Combobox(frame, textvariable=self.meal_text,
                                      values=MEAL_TYPES, state="readonly", width=10)
            else:
                widget = ttk.Entry(frame, textvariable=variable,
                                   width=18 if label == "Food" else 9)
            widget.grid(row=1, column=column, padx=3, pady=2)
        ttk.Button(frame, text="Add Entry", command=self.add_entry).grid(
            row=1, column=len(fields), padx=6)

    def _build_table(self) -> None:
        """Create the table of entries for the selected day."""
        frame = ttk.Frame(self.root, padding=(8, 4))
        frame.pack(fill="both", expand=True)
        columns = ("meal", "food", "calories", "protein", "carbs", "fat")
        headings = ("Meal", "Food", "Calories", "Protein", "Carbs", "Fat")
        self.table = ttk.Treeview(frame, columns=columns, show="headings", height=8)
        for column, heading in zip(columns, headings):
            self.table.heading(column, text=heading)
            self.table.column(column, width=200 if column == "food" else 90, anchor="center")
        self.table.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="left", fill="y")
        ttk.Button(self.root, text="Delete Selected",
                   command=self.delete_selected).pack(anchor="e", padx=8)

    def _build_weekly_panel(self) -> None:
        """Create the 7-day summary panel."""
        frame = ttk.LabelFrame(self.root, text="Last 7 Days", padding=8)
        frame.pack(fill="x", padx=8, pady=8)
        self.weekly_label = ttk.Label(frame, justify="left", font=("Courier", 10))
        self.weekly_label.pack(anchor="w")

    # ---------- actions ----------
    def shift_day(self, days: int) -> None:
        """Move the viewed day forward or backward.

        Args:
            days: Number of days to move (negative goes back).
        """
        self.current_date += timedelta(days=days)
        self.refresh()

    def go_to_today(self) -> None:
        """Jump to today's date."""
        self.current_date = date.today()
        self.refresh()

    def go_to_typed_date(self) -> None:
        """Jump to the date typed into the date box."""
        try:
            self.current_date = validate_date(self.date_text.get())
        except ValidationError as error:
            messagebox.showerror("Invalid date", str(error))
            self.date_text.set(self.current_date.strftime(DATE_FORMAT))
            return
        self.refresh()

    def add_entry(self) -> None:
        """Validate the form and save a new entry."""
        try:
            meal = validate_meal(self.meal_text.get())
            food = validate_food_name(self.food_text.get())
            calories = validate_calories(self.calories_text.get())
            protein = validate_macro(self.protein_text.get(), "Protein")
            carbs = validate_macro(self.carbs_text.get(), "Carbs")
            fat = validate_macro(self.fat_text.get(), "Fat")
        except ValidationError as error:
            messagebox.showerror("Invalid input", str(error))
            return
        try:
            self.storage.add_entry(self.current_date, meal, food,
                                   calories, protein, carbs, fat)
        except StorageError as error:
            messagebox.showerror("Save failed", str(error))
            return
        for variable in (self.food_text, self.calories_text, self.protein_text,
                         self.carbs_text, self.fat_text):
            variable.set("")
        self.refresh()

    def delete_selected(self) -> None:
        """Delete the highlighted table row after confirmation."""
        selection = self.table.selection()
        if not selection:
            messagebox.showinfo("Nothing selected", "Select an entry to delete first.")
            return
        if not messagebox.askyesno("Confirm", "Delete the selected entry?"):
            return
        try:
            self.storage.delete_entry(int(selection[0]))
        except (StorageError, ValueError) as error:
            messagebox.showerror("Delete failed", str(error))
            return
        self.refresh()

    def change_goal(self) -> None:
        """Ask the user for a new daily goal and save it."""
        answer = simpledialog.askstring("Daily goal", "Calories per day:",
                                        initialvalue=str(self.goal), parent=self.root)
        if answer is None:
            return
        try:
            new_goal = validate_goal(answer)
            self.storage.save_goal(new_goal)
        except (ValidationError, StorageError) as error:
            messagebox.showerror("Goal not saved", str(error))
            return
        self.goal = new_goal
        self.refresh()

    # ---------- display ----------
    def refresh(self) -> None:
        """Reload data from disk and redraw every part of the window."""
        try:
            all_entries = self.storage.load_entries()
        except StorageError as error:
            messagebox.showerror("Load failed", str(error))
            all_entries = []

        day_entries = calculations.entries_for_date(all_entries, self.current_date)
        eaten = calculations.total_calories(day_entries)
        remaining = self.goal - eaten
        protein, carbs, fat = calculations.total_macros(day_entries)

        self.date_text.set(self.current_date.strftime(DATE_FORMAT))
        status = f"{remaining} kcal left" if remaining >= 0 else f"{-remaining} kcal over"
        self.summary_text.set(f"{eaten} / {self.goal} kcal  ({status})")
        self.summary_label.configure(foreground="red" if remaining < 0 else "black")
        self.progress.configure(maximum=self.goal, value=min(eaten, self.goal))
        self.macro_text.set(f"Protein {protein} g  |  Carbs {carbs} g  |  Fat {fat} g")

        self.table.delete(*self.table.get_children())
        for entry in day_entries:
            self.table.insert("", "end", iid=str(entry.entry_id), values=(
                entry.meal, entry.food_name, entry.calories,
                entry.protein_g, entry.carbs_g, entry.fat_g))

        weekly = calculations.weekly_totals(all_entries, self.current_date)
        lines = [f"{day.strftime('%a %Y-%m-%d')}  {calories:>5} kcal"
                 for day, calories in weekly]
        lines.append(f"Average on logged days: {calculations.average_calories(weekly)} kcal")
        self.weekly_label.configure(text="\n".join(lines))
