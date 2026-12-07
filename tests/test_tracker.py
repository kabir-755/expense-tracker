import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tracker.database import Database
from tracker.importer import import_csv
from tracker.models import Expense, parse_amount, parse_date

SAMPLE = os.path.join(os.path.dirname(__file__), "..", "sample_data", "sample_bank.csv")


class TestModels(unittest.TestCase):
    def test_parse_amount_valid(self):
        self.assertEqual(parse_amount("$1,234.567"), 1234.57)

    def test_parse_amount_invalid(self):
        for bad in ("abc", "-5", "0"):
            with self.assertRaises(ValueError):
                parse_amount(bad)

    def test_parse_date(self):
        self.assertEqual(parse_date("2026-11-03"), "2026-11-03")
        with self.assertRaises(ValueError):
            parse_date("11/03/2026")


class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.db = Database(":memory:")

    def tearDown(self):
        self.db.close()

    def test_add_and_get(self):
        new_id = self.db.add_expense(Expense(10.0, "Food", "Lunch", "2026-11-01"))
        e = self.db.get_expense(new_id)
        self.assertEqual(e.category, "food")  # normalized to lowercase
        self.assertEqual(e.amount, 10.0)

    def test_update_and_delete(self):
        new_id = self.db.add_expense(Expense(10.0, "food", "Lunch", "2026-11-01"))
        self.assertTrue(self.db.update_expense(new_id, amount=15.0))
        self.assertEqual(self.db.get_expense(new_id).amount, 15.0)
        self.assertTrue(self.db.delete_expense(new_id))
        self.assertIsNone(self.db.get_expense(new_id))

    def test_month_filter_and_totals(self):
        self.db.add_expense(Expense(10, "food", "", "2026-10-01"))
        self.db.add_expense(Expense(20, "food", "", "2026-11-01"))
        self.db.add_expense(Expense(5, "fun", "", "2026-11-02"))
        self.assertEqual(len(self.db.list_expenses(month="2026-11")), 2)
        self.assertEqual(self.db.totals_by_category("2026-11"),
                         [("food", 20.0), ("fun", 5.0)])
        self.assertEqual(self.db.totals_by_month(),
                         [("2026-10", 10.0), ("2026-11", 25.0)])

    def test_budget_upsert(self):
        self.db.set_budget("food", 100)
        self.db.set_budget("food", 150)
        self.assertEqual(self.db.get_budgets(), {"food": 150})


class TestImporter(unittest.TestCase):
    def test_import_skips_duplicates_and_bad_rows(self):
        db = Database(":memory:")
        imported, dupes, bad = import_csv(db, SAMPLE)
        self.assertEqual((imported, dupes, bad), (10, 1, 1))
        # Importing again adds nothing
        imported, dupes, bad = import_csv(db, SAMPLE)
        self.assertEqual(imported, 0)
        db.close()


if __name__ == "__main__":
    unittest.main()
