"""Pure calculation helpers (no GUI or file access)."""

from datetime import date, timedelta

from models import FoodEntry


def entries_for_date(entries: list[FoodEntry], target_date: date) -> list[FoodEntry]:
    """Filter entries down to one day.

    Args:
        entries: All saved entries.
        target_date: The day to keep.

    Returns:
        Entries logged on target_date.
    """
    return [entry for entry in entries if entry.entry_date == target_date]


def total_calories(entries: list[FoodEntry]) -> int:
    """Add up calories.

    Args:
        entries: Entries to total.

    Returns:
        Total kilocalories.
    """
    return sum(entry.calories for entry in entries)


def total_macros(entries: list[FoodEntry]) -> tuple[float, float, float]:
    """Add up macronutrients.

    Args:
        entries: Entries to total.

    Returns:
        A tuple of (protein, carbs, fat) in grams.
    """
    protein = round(sum(entry.protein_g for entry in entries), 1)
    carbs = round(sum(entry.carbs_g for entry in entries), 1)
    fat = round(sum(entry.fat_g for entry in entries), 1)
    return protein, carbs, fat


def weekly_totals(entries: list[FoodEntry], end_date: date,
                  days: int = 7) -> list[tuple[date, int]]:
    """Calculate calorie totals for the days ending at end_date.

    Args:
        entries: All saved entries.
        end_date: The last day of the range.
        days: How many days to include.

    Returns:
        A list of (date, calories) pairs, oldest day first.
    """
    result: list[tuple[date, int]] = []
    for offset in range(days - 1, -1, -1):
        day = end_date - timedelta(days=offset)
        result.append((day, total_calories(entries_for_date(entries, day))))
    return result


def average_calories(daily_totals: list[tuple[date, int]]) -> int:
    """Average calories across days that have at least one logged entry.

    Args:
        daily_totals: Output of weekly_totals.

    Returns:
        Rounded average, or 0 if nothing was logged.
    """
    logged = [calories for _, calories in daily_totals if calories > 0]
    return round(sum(logged) / len(logged)) if logged else 0
