import csv
from typing import Tuple

from .database import Database
from .models import Expense, parse_amount, parse_date


def import_csv(db: Database, path: str) -> Tuple[int, int, int]:
    """
    Import expenses from a CSV with columns: date, amount, category, description.
    Returns (imported, duplicates_skipped, bad_rows_skipped).
    """
    imported = duplicates = bad = 0
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                expense = Expense(
                    amount=parse_amount(row["amount"]),
                    category=(row.get("category") or "uncategorized").strip(),
                    description=(row.get("description") or "").strip(),
                    date=parse_date(row["date"]),
                )
            except (ValueError, KeyError):
                bad += 1
                continue
            if db.expense_exists(expense):
                duplicates += 1
                continue
            db.add_expense(expense)
            imported += 1
    return imported, duplicates, bad
