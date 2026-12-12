"""File-based persistence: food entries in a CSV file, goal in a text file."""

import csv
from datetime import date
from pathlib import Path

from models import FoodEntry
from validation import DATE_FORMAT

CSV_HEADERS: list[str] = [
    "entry_id", "entry_date", "meal", "food_name",
    "calories", "protein_g", "carbs_g", "fat_g",
]
DEFAULT_GOAL: int = 2000


class StorageError(Exception):
    """Raised when reading or writing data files fails."""


class EntryStorage:
    """Reads and writes food entries (CSV) and the daily calorie goal (txt)."""

    def __init__(self, data_directory: Path) -> None:
        """Create the storage object and make sure the data folder exists.

        Args:
            data_directory: Folder holding entries.csv and goal.txt.

        Raises:
            StorageError: If the folder cannot be created.
        """
        self.entries_path: Path = data_directory / "entries.csv"
        self.goal_path: Path = data_directory / "goal.txt"
        try:
            data_directory.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            raise StorageError(f"Could not create data folder: {error}")

    def load_entries(self) -> list[FoodEntry]:
        """Load every saved entry, skipping any malformed rows.

        Returns:
            A list of FoodEntry objects (empty if no file exists yet).

        Raises:
            StorageError: If the file exists but cannot be read.
        """
        if not self.entries_path.exists():
            return []
        entries: list[FoodEntry] = []
        try:
            with open(self.entries_path, newline="", encoding="utf-8") as file:
                for row in csv.DictReader(file):
                    try:
                        entries.append(self._row_to_entry(row))
                    except (KeyError, ValueError, TypeError):
                        continue  # skip corrupted row
        except (OSError, csv.Error) as error:
            raise StorageError(f"Could not read entries: {error}")
        return entries

    def add_entry(self, entry_date: date, meal: str, food_name: str,
                  calories: int, protein_g: float, carbs_g: float,
                  fat_g: float) -> FoodEntry:
        """Append a new entry to the CSV file.

        Args:
            entry_date: Day the food was eaten.
            meal: Meal type.
            food_name: Food description.
            calories: Calories in kcal.
            protein_g: Protein grams.
            carbs_g: Carbohydrate grams.
            fat_g: Fat grams.

        Returns:
            The saved FoodEntry including its new id.

        Raises:
            StorageError: If the file cannot be written.
        """
        existing = self.load_entries()
        next_id = max((entry.entry_id for entry in existing), default=0) + 1
        entry = FoodEntry(next_id, entry_date, meal, food_name,
                          calories, protein_g, carbs_g, fat_g)
        self._write_all(existing + [entry])
        return entry

    def delete_entry(self, entry_id: int) -> None:
        """Remove the entry with the given id.

        Args:
            entry_id: Id of the entry to remove.

        Raises:
            StorageError: If the file cannot be read or written.
        """
        remaining = [e for e in self.load_entries() if e.entry_id != entry_id]
        self._write_all(remaining)

    def load_goal(self) -> int:
        """Load the daily calorie goal.

        Returns:
            The saved goal, or DEFAULT_GOAL if missing or unreadable.
        """
        try:
            return int(self.goal_path.read_text(encoding="utf-8").strip())
        except (OSError, ValueError):
            return DEFAULT_GOAL

    def save_goal(self, goal: int) -> None:
        """Save the daily calorie goal.

        Args:
            goal: Calories per day.

        Raises:
            StorageError: If the file cannot be written.
        """
        try:
            self.goal_path.write_text(str(goal), encoding="utf-8")
        except OSError as error:
            raise StorageError(f"Could not save goal: {error}")

    def _write_all(self, entries: list[FoodEntry]) -> None:
        """Overwrite the CSV file with the given entries.

        Args:
            entries: Complete list of entries to save.

        Raises:
            StorageError: If the file cannot be written.
        """
        try:
            with open(self.entries_path, "w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(CSV_HEADERS)
                for e in entries:
                    writer.writerow([
                        e.entry_id, e.entry_date.strftime(DATE_FORMAT), e.meal,
                        e.food_name, e.calories, e.protein_g, e.carbs_g, e.fat_g,
                    ])
        except OSError as error:
            raise StorageError(f"Could not write entries: {error}")

    @staticmethod
    def _row_to_entry(row: dict[str, str]) -> FoodEntry:
        """Convert one CSV row into a FoodEntry.

        Args:
            row: A dictionary produced by csv.DictReader.

        Returns:
            The matching FoodEntry.

        Raises:
            KeyError, ValueError: If the row is missing or has bad fields.
        """
        from datetime import datetime
        return FoodEntry(
            entry_id=int(row["entry_id"]),
            entry_date=datetime.strptime(row["entry_date"], DATE_FORMAT).date(),
            meal=row["meal"],
            food_name=row["food_name"],
            calories=int(row["calories"]),
            protein_g=float(row["protein_g"]),
            carbs_g=float(row["carbs_g"]),
            fat_g=float(row["fat_g"]),
        )
