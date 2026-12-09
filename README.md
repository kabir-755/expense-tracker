![Tests](https://github.com/kabir-755/expense-tracker/actions/workflows/tests.yml/badge.svg)

# Expense Tracker

A command-line expense tracker written in Python. Log spending, import bank CSVs,
set monthly budgets, and generate summaries and charts. Data is stored in SQLite.

![Spending by category](docs/category_chart.png)

## Features
- Add, list, edit, and delete expenses with input validation
- Monthly and per-category summaries (SQL `GROUP BY` aggregation)
- Pie chart (by category) and line chart (monthly trend) via matplotlib
- CSV import with duplicate detection and bad-row skipping
- Per-category monthly budgets with over-budget warnings
- Unit tests using `unittest` (in-memory SQLite)

## Setup
```bash
pip install -r requirements.txt
```

## Usage
```bash
python main.py add 12.50 food "Lunch" --date 2026-11-03
python main.py list --month 2026-11
python main.py edit 3 --amount 14.00
python main.py delete 3
python main.py budget groceries 150
python main.py import sample_data/sample_bank.csv
python main.py report --month 2026-11 --chart
```
## Example output

```
$ python main.py import sample_data/sample_bank.csv
Imported 10, skipped 1 duplicates and 1 invalid rows.

$ python main.py budget groceries 50
Budget for groceries set to $50.00/month.

$ python main.py report --month 2026-11
Spending summary for 2026-11
----------------------------
textbooks       $   120.00  (44.5%)
transport       $    60.00  (22.2%)
groceries       $    55.20  (20.4%)
entertainment   $    25.00  ( 9.3%)
food            $     9.75  ( 3.6%)
----------------------------
TOTAL           $   269.95

Budget warnings:
  ! groceries: $55.20 spent, limit $50.00 (over by $5.20)
```

## Run tests
```bash
python -m unittest discover -s tests -v
```

## Project structure
```
main.py            CLI entry point (argparse)
tracker/models.py  Expense dataclass + input parsing/validation
tracker/database.py SQLite access layer
tracker/importer.py CSV import
tracker/reports.py  Summaries, budget checks, charts
tests/             Unit tests
```

## Ideas for extending it
- Flask API or web dashboard
- Recurring expenses
- Export reports to PDF
- Auto-categorize by keywords in the description
