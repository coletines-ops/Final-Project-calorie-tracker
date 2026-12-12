"""Data models for the calorie tracker."""

from dataclasses import dataclass
from datetime import date

MEAL_TYPES: tuple[str, ...] = ("Breakfast", "Lunch", "Dinner", "Snack")


@dataclass(frozen=True)
class FoodEntry:
    """A single logged food item.

    Attributes:
        entry_id: Unique integer identifier for the entry.
        entry_date: The day the food was eaten.
        meal: One of the values in MEAL_TYPES.
        food_name: Description of the food.
        calories: Energy in kilocalories.
        protein_g: Protein in grams.
        carbs_g: Carbohydrates in grams.
        fat_g: Fat in grams.
    """

    entry_id: int
    entry_date: date
    meal: str
    food_name: str
    calories: int
    protein_g: float
    carbs_g: float
    fat_g: float
