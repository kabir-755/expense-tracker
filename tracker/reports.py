from typing import Optional

from .database import Database


def print_summary(db: Database, month: Optional[str] = None):
    title = f"Spending summary for {month}" if month else "Spending summary (all time)"
    print(f"\n{title}\n" + "-" * len(title))
    totals = db.totals_by_category(month)
    if not totals:
        print("No expenses found.")
        return
    grand_total = sum(t for _, t in totals)
    for category, total in totals:
        share = total / grand_total * 100
        print(f"{category:<15} ${total:>9.2f}  ({share:4.1f}%)")
    print("-" * len(title))
    print(f"{'TOTAL':<15} ${grand_total:>9.2f}")

    if month:
        check_budgets(db, totals)


def check_budgets(db: Database, totals):
    budgets = db.get_budgets()
    spent = dict(totals)
    warned = False
    for category, limit in budgets.items():
        amount = spent.get(category, 0)
        if amount > limit:
            if not warned:
                print("\nBudget warnings:")
                warned = True
            print(f"  ! {category}: ${amount:.2f} spent, limit ${limit:.2f} "
                  f"(over by ${amount - limit:.2f})")


def chart_by_category(db: Database, month: Optional[str] = None,
                      output: str = "category_chart.png"):
    import matplotlib
    matplotlib.use("Agg")  # works without a display
    import matplotlib.pyplot as plt

    totals = db.totals_by_category(month)
    if not totals:
        print("Nothing to chart.")
        return
    labels, values = zip(*totals)
    plt.figure(figsize=(7, 5))
    plt.pie(values, labels=labels, autopct="%1.1f%%", startangle=90)
    plt.title(f"Spending by category ({month or 'all time'})")
    plt.tight_layout()
    plt.savefig(output, dpi=150)
    plt.close()
    print(f"Saved chart to {output}")


def chart_over_time(db: Database, output: str = "monthly_chart.png"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    data = db.totals_by_month()
    if not data:
        print("Nothing to chart.")
        return
    months, values = zip(*data)
    plt.figure(figsize=(8, 5))
    plt.plot(months, values, marker="o")
    plt.title("Total spending per month")
    plt.xlabel("Month")
    plt.ylabel("Amount ($)")
    plt.xticks(rotation=45)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(output, dpi=150)
    plt.close()
    print(f"Saved chart to {output}")
