"""Validation helpers for keyboard input coming from the GUI."""

from datetime import date, datetime

from models import MEAL_TYPES

DATE_FORMAT: str = "%Y-%m-%d"
MAX_CALORIES: int = 10000
MAX_MACRO_GRAMS: float = 1000.0
MIN_GOAL: int = 500
MAX_GOAL: int = 10000
MAX_FOOD_NAME_LENGTH: int = 60


class ValidationError(ValueError):
    """Raised when user input fails validation."""


def validate_date(text: str) -> date:
    """Convert YYYY-MM-DD text into a date.

    Args:
        text: Raw text typed by the user.

    Returns:
        The parsed date.

    Raises:
        ValidationError: If the text is not a valid date in YYYY-MM-DD format.
    """
    try:
        return datetime.strptime(text.strip(), DATE_FORMAT).date()
    except ValueError:
        raise ValidationError("Date must be a real date formatted YYYY-MM-DD.")


def validate_meal(text: str) -> str:
    """Confirm the meal is one of the known meal types.

    Args:
        text: The selected meal name.

    Returns:
        The meal name.

    Raises:
        ValidationError: If the meal is not in MEAL_TYPES.
    """
    if text not in MEAL_TYPES:
        raise ValidationError(f"Meal must be one of: {', '.join(MEAL_TYPES)}.")
    return text


def validate_food_name(text: str) -> str:
    """Validate and clean a food name.

    Args:
        text: Raw food name text.

    Returns:
        The stripped food name. Commas are not allowed to keep CSV tidy.

    Raises:
        ValidationError: If the name is empty, too long, or contains a comma.
    """
    cleaned = text.strip()
    if not cleaned:
        raise ValidationError("Food name cannot be empty.")
    if len(cleaned) > MAX_FOOD_NAME_LENGTH:
        raise ValidationError(f"Food name must be {MAX_FOOD_NAME_LENGTH} characters or fewer.")
    if "," in cleaned:
        raise ValidationError("Food name cannot contain commas.")
    return cleaned


def validate_calories(text: str) -> int:
    """Validate a calorie amount.

    Args:
        text: Raw calorie text.

    Returns:
        Calories as an integer between 1 and MAX_CALORIES.

    Raises:
        ValidationError: If the text is not a whole number in range.
    """
    try:
        value = int(text.strip())
    except ValueError:
        raise ValidationError("Calories must be a whole number.")
    if not 1 <= value <= MAX_CALORIES:
        raise ValidationError(f"Calories must be between 1 and {MAX_CALORIES}.")
    return value


def validate_macro(text: str, label: str) -> float:
    """Validate an optional macronutrient amount in grams.

    Args:
        text: Raw gram text. Blank means 0.
        label: Name of the macro, used in error messages.

    Returns:
        Grams as a float between 0 and MAX_MACRO_GRAMS.

    Raises:
        ValidationError: If the text is not a number in range.
    """
    cleaned = text.strip()
    if not cleaned:
        return 0.0
    try:
        value = float(cleaned)
    except ValueError:
        raise ValidationError(f"{label} must be a number.")
    if not 0 <= value <= MAX_MACRO_GRAMS:
        raise ValidationError(f"{label} must be between 0 and {MAX_MACRO_GRAMS:.0f} grams.")
    return round(value, 1)


def validate_goal(text: str) -> int:
    """Validate a daily calorie goal.

    Args:
        text: Raw goal text.

    Returns:
        The goal as an integer between MIN_GOAL and MAX_GOAL.

    Raises:
        ValidationError: If the text is not a whole number in range.
    """
    try:
        value = int(text.strip())
    except ValueError:
        raise ValidationError("Goal must be a whole number.")
    if not MIN_GOAL <= value <= MAX_GOAL:
        raise ValidationError(f"Goal must be between {MIN_GOAL} and {MAX_GOAL}.")
    return value
