"""Save the final report's exploratory charts from the Olist database."""

import argparse
import sqlite3
from datetime import date
from pathlib import Path

import matplotlib.dates as dates
import matplotlib.pyplot as plt

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("database", type=Path, nargs="?", default=Path("olist.db"))
parser.add_argument("--output", type=Path, default=Path("figures"))
args = parser.parse_args()
args.output.mkdir(parents=True, exist_ok=True)

with sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro", uri=True) as db:
    monthly = db.execute("""
        SELECT strftime('%Y-%m-01', order_purchase_timestamp) AS month, COUNT(*)
        FROM orders
        GROUP BY month
        ORDER BY month
    """).fetchall()
    shopper_counts = db.execute("""
        WITH shopper_orders AS (
            SELECT c.customer_unique_id, COUNT(DISTINCT o.order_id) AS orders
            FROM orders AS o
            JOIN customers AS c ON c.customer_id = o.customer_id
            GROUP BY c.customer_unique_id
        )
        SELECT SUM(orders = 1), SUM(orders = 2), SUM(orders >= 3)
        FROM shopper_orders
    """).fetchone()

figure, ax = plt.subplots(figsize=(9, 4))
ax.bar([date.fromisoformat(month) for month, _ in monthly],
       [count for _, count in monthly], width=24, color="#286880")
ax.set(title="Olist orders by month", ylabel="Orders")
ax.xaxis.set_major_locator(dates.MonthLocator(interval=3))
ax.xaxis.set_major_formatter(dates.DateFormatter("%b %Y"))
ax.spines[["top", "right"]].set_visible(False)
ax.set_axisbelow(True)
ax.grid(axis="y", alpha=0.25)
figure.tight_layout()
figure.savefig(args.output / "orders_by_month.png", dpi=200)
plt.close(figure)

figure, ax = plt.subplots(figsize=(7, 4))
bars = ax.bar(["1", "2", "3+"], shopper_counts, color="#286880")
ax.bar_label(bars, labels=[f"{count:,}" for count in shopper_counts], padding=3)
ax.set(title="Orders per Olist shopper", xlabel="Number of orders", ylabel="Shoppers",
       ylim=(0, max(shopper_counts) * 1.12))
ax.spines[["top", "right"]].set_visible(False)
ax.set_axisbelow(True)
ax.grid(axis="y", alpha=0.25)
figure.tight_layout()
figure.savefig(args.output / "orders_per_shopper.png", dpi=200)
plt.close(figure)

print("Orders per shopper (1, 2, 3+):", shopper_counts)
print("Figures saved to", args.output)
