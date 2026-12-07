from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional


@dataclass
class Expense:
    amount: float
    category: str
    description: str
    date: str  # ISO format: YYYY-MM-DD
    id: Optional[int] = None


def parse_amount(value: str) -> float:
    """Convert user input to a positive float, or raise ValueError."""
    try:
        amount = float(str(value).replace("$", "").replace(",", "").strip())
    except ValueError:
        raise ValueError(f"Invalid amount: {value!r}")
    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    return round(amount, 2)


def parse_date(value: str) -> str:
    """Validate a YYYY-MM-DD date string and return it normalized."""
    try:
        return datetime.strptime(value.strip(), "%Y-%m-%d").date().isoformat()
    except ValueError:
        raise ValueError(f"Invalid date: {value!r} (use YYYY-MM-DD)")


def today() -> str:
    return date.today().isoformat()
