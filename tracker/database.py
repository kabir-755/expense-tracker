import sqlite3
from typing import List, Optional

from .models import Expense


class Database:
    def __init__(self, path: str = "expenses.db"):
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self):
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                amount      REAL NOT NULL CHECK (amount > 0),
                category    TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                date        TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS budgets (
                category TEXT PRIMARY KEY,
                monthly_limit REAL NOT NULL CHECK (monthly_limit > 0)
            );
            """
        )
        self.conn.commit()

    @staticmethod
    def _row_to_expense(row: sqlite3.Row) -> Expense:
        return Expense(
            id=row["id"],
            amount=row["amount"],
            category=row["category"],
            description=row["description"],
            date=row["date"],
        )

    # ---- CRUD ----
    def add_expense(self, e: Expense) -> int:
        cur = self.conn.execute(
            "INSERT INTO expenses (amount, category, description, date) VALUES (?, ?, ?, ?)",
            (e.amount, e.category.lower(), e.description, e.date),
        )
        self.conn.commit()
        return cur.lastrowid

    def get_expense(self, expense_id: int) -> Optional[Expense]:
        row = self.conn.execute(
            "SELECT * FROM expenses WHERE id = ?", (expense_id,)
        ).fetchone()
        return self._row_to_expense(row) if row else None

    def list_expenses(self, month: Optional[str] = None,
                      category: Optional[str] = None) -> List[Expense]:
        query = "SELECT * FROM expenses WHERE 1=1"
        params: list = []
        if month:
            query += " AND substr(date, 1, 7) = ?"
            params.append(month)
        if category:
            query += " AND category = ?"
            params.append(category.lower())
        query += " ORDER BY date DESC, id DESC"
        rows = self.conn.execute(query, params).fetchall()
        return [self._row_to_expense(r) for r in rows]

    def update_expense(self, expense_id: int, **fields) -> bool:
        allowed = {"amount", "category", "description", "date"}
        updates = {k: v for k, v in fields.items() if k in allowed and v is not None}
        if not updates:
            return False
        if "category" in updates:
            updates["category"] = updates["category"].lower()
        set_clause = ", ".join(f"{k} = ?" for k in updates)
        cur = self.conn.execute(
            f"UPDATE expenses SET {set_clause} WHERE id = ?",
            (*updates.values(), expense_id),
        )
        self.conn.commit()
        return cur.rowcount > 0

    def delete_expense(self, expense_id: int) -> bool:
        cur = self.conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        self.conn.commit()
        return cur.rowcount > 0

    def expense_exists(self, e: Expense) -> bool:
        """Used by the CSV importer to skip duplicates."""
        row = self.conn.execute(
            """SELECT 1 FROM expenses
               WHERE amount = ? AND category = ? AND description = ? AND date = ?""",
            (e.amount, e.category.lower(), e.description, e.date),
        ).fetchone()
        return row is not None

    # ---- Reports ----
    def totals_by_category(self, month: Optional[str] = None):
        query = "SELECT category, SUM(amount) AS total FROM expenses"
        params: list = []
        if month:
            query += " WHERE substr(date, 1, 7) = ?"
            params.append(month)
        query += " GROUP BY category ORDER BY total DESC"
        return [(r["category"], r["total"]) for r in self.conn.execute(query, params)]

    def totals_by_month(self):
        rows = self.conn.execute(
            """SELECT substr(date, 1, 7) AS month, SUM(amount) AS total
               FROM expenses GROUP BY month ORDER BY month"""
        )
        return [(r["month"], r["total"]) for r in rows]

    # ---- Budgets ----
    def set_budget(self, category: str, limit: float):
        self.conn.execute(
            """INSERT INTO budgets (category, monthly_limit) VALUES (?, ?)
               ON CONFLICT(category) DO UPDATE SET monthly_limit = excluded.monthly_limit""",
            (category.lower(), limit),
        )
        self.conn.commit()

    def get_budgets(self):
        rows = self.conn.execute("SELECT category, monthly_limit FROM budgets")
        return {r["category"]: r["monthly_limit"] for r in rows}

    def close(self):
        self.conn.close()
