"""Input validation helpers shared by the REST routes."""
from __future__ import annotations


class ValidationError(ValueError):
    """Raised when a request payload fails validation."""

    def __init__(self, errors: dict[str, str]):
        super().__init__("Invalid input")
        self.errors = errors


def validate_numbers(payload: dict, rules: dict[str, tuple[float, float]], required: bool = True) -> dict:
    """Validate and coerce numeric fields against inclusive (min, max) bounds."""
    errors: dict[str, str] = {}
    cleaned: dict[str, float] = {}
    for field, (low, high) in rules.items():
        raw = payload.get(field)
        if raw is None or raw == "":
            if required:
                errors[field] = "This field is required."
            continue
        try:
            value = float(raw)
        except (TypeError, ValueError):
            errors[field] = "Enter a valid number."
            continue
        if not low <= value <= high:
            errors[field] = f"Value must be between {low:g} and {high:g}."
            continue
        cleaned[field] = value
    if errors:
        raise ValidationError(errors)
    return cleaned


def validate_choice(payload: dict, field: str, choices: list[str], default: str | None = None) -> str:
    raw = payload.get(field, default)
    if raw is None or raw == "":
        if default is not None:
            return default
        raise ValidationError({field: "This field is required."})
    value = str(raw).strip().lower()
    if value not in [choice.lower() for choice in choices]:
        raise ValidationError({field: f"Must be one of: {', '.join(choices)}."})
    return value
