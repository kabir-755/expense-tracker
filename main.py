"""Expense Tracker CLI.

Examples:
    python main.py add 12.50 food "Lunch" --date 2026-11-03
    python main.py list --month 2026-11
    python main.py report --month 2026-11 --chart
    python main.py import sample_data/sample_bank.csv
    python main.py budget food 200
"""
import argparse
import sys

from tracker import reports
from tracker.database import Database
from tracker.importer import import_csv
from tracker.models import Expense, parse_amount, parse_date, today


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Track and analyze your spending.")
    p.add_argument("--db", default="expenses.db", help="path to SQLite database")
    sub = p.add_subparsers(dest="command", required=True)

    a = sub.add_parser("add", help="add an expense")
    a.add_argument("amount")
    a.add_argument("category")
    a.add_argument("description", nargs="?", default="")
    a.add_argument("--date", default=None, help="YYYY-MM-DD (default: today)")

    l = sub.add_parser("list", help="list expenses")
    l.add_argument("--month", help="filter by YYYY-MM")
    l.add_argument("--category")

    e = sub.add_parser("edit", help="edit an expense")
    e.add_argument("id", type=int)
    e.add_argument("--amount")
    e.add_argument("--category")
    e.add_argument("--description")
    e.add_argument("--date")

    d = sub.add_parser("delete", help="delete an expense")
    d.add_argument("id", type=int)

    r = sub.add_parser("report", help="spending summary and charts")
    r.add_argument("--month", help="YYYY-MM (default: all time)")
    r.add_argument("--chart", action="store_true", help="save PNG charts")

    i = sub.add_parser("import", help="import expenses from a CSV")
    i.add_argument("file")

    b = sub.add_parser("budget", help="set a monthly budget for a category")
    b.add_argument("category")
    b.add_argument("limit")

    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    db = Database(args.db)
    try:
        if args.command == "add":
            expense = Expense(
                amount=parse_amount(args.amount),
                category=args.category,
                description=args.description,
                date=parse_date(args.date) if args.date else today(),
            )
            new_id = db.add_expense(expense)
            print(f"Added expense #{new_id}.")

        elif args.command == "list":
            expenses = db.list_expenses(args.month, args.category)
            if not expenses:
                print("No expenses found.")
            for x in expenses:
                print(f"#{x.id:<4} {x.date}  ${x.amount:>8.2f}  {x.category:<12} {x.description}")

        elif args.command == "edit":
            ok = db.update_expense(
                args.id,
                amount=parse_amount(args.amount) if args.amount else None,
                category=args.category,
                description=args.description,
                date=parse_date(args.date) if args.date else None,
            )
            print("Updated." if ok else f"No expense #{args.id} (or nothing to change).")

        elif args.command == "delete":
            print("Deleted." if db.delete_expense(args.id) else f"No expense #{args.id}.")

        elif args.command == "report":
            reports.print_summary(db, args.month)
            if args.chart:
                reports.chart_by_category(db, args.month)
                reports.chart_over_time(db)

        elif args.command == "import":
            imported, dupes, bad = import_csv(db, args.file)
            print(f"Imported {imported}, skipped {dupes} duplicates and {bad} invalid rows.")

        elif args.command == "budget":
            db.set_budget(args.category, parse_amount(args.limit))
            print(f"Budget for {args.category} set to ${parse_amount(args.limit):.2f}/month.")
    except (ValueError, FileNotFoundError) as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1
    finally:
        db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
