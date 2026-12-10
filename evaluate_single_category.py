"""Compare three single-category rankings at a fixed budget of 500 shoppers."""

import argparse
import math
import sqlite3
from pathlib import Path

import numpy as np
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

category = "cama_mesa_banho"
sql = """
WITH window_orders AS (
    SELECT c.customer_unique_id AS shopper, o.order_id,
           o.order_purchase_timestamp AS purchased_at
    FROM orders AS o JOIN customers AS c ON c.customer_id = o.customer_id
    WHERE o.order_purchase_timestamp >= date(:cutoff, '-90 days')
      AND o.order_purchase_timestamp < date(:cutoff, '+30 days')
),
history AS (
    SELECT shopper, MAX(purchased_at) AS latest, COUNT(DISTINCT order_id) AS frequency
    FROM window_orders WHERE purchased_at < :cutoff GROUP BY shopper
),
category_orders AS (
    SELECT DISTINCT w.shopper, w.order_id, w.purchased_at, p.product_category_name AS category
    FROM window_orders AS w
    JOIN order_items AS i ON w.order_id = i.order_id
    JOIN products AS p ON i.product_id = p.product_id
    WHERE p.product_category_name IS NOT NULL AND p.product_category_name <> ''
),
category_history AS (
    SELECT shopper, category, MAX(purchased_at) AS latest, COUNT(*) AS frequency
    FROM category_orders WHERE purchased_at < :cutoff GROUP BY shopper, category
),
ranked AS (
    SELECT shopper, category, ROW_NUMBER() OVER (
      PARTITION BY shopper ORDER BY frequency DESC, latest DESC, category
    ) AS rank FROM category_history
),
future AS (
    SELECT DISTINCT shopper FROM category_orders
    WHERE purchased_at >= :cutoff AND category = :category
)
SELECT h.shopper, julianday(:cutoff)-julianday(h.latest), h.frequency,
       ranked.category, coalesce(julianday(:cutoff)-julianday(ch.latest), 91),
       coalesce(ch.frequency, 0), future.shopper IS NOT NULL AS bought
FROM history AS h
LEFT JOIN ranked ON ranked.shopper = h.shopper AND ranked.rank = 1
LEFT JOIN category_history AS ch ON ch.shopper = h.shopper AND ch.category = :category
LEFT JOIN future ON future.shopper = h.shopper
ORDER BY h.shopper
"""

def load(db, month):
    rows = db.execute(sql, {"cutoff": f"2018-{month:02d}-01", "category": category}).fetchall()
    features = [
        {
            "order_recency": recency / 90,
            "order_frequency": math.log1p(frequency),
            "main_category": main_category or "unknown",
            "target_recency": target_recency / 90,
            "target_frequency": math.log1p(target_frequency),
            "bought_category_before": target_frequency > 0,
        }
        for _, recency, frequency, main_category, target_recency, target_frequency, _ in rows
    ]
    labels = np.array([row[-1] for row in rows])
    print(f"{month:02d}: {len(rows)} shoppers, {sum(labels)} positives", flush=True)
    return rows, features, labels

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("database", type=Path, nargs="?", default=Path("olist.db"))
args = parser.parse_args()
with sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro", uri=True) as db:
    train_x, train_y = [], []
    for month in range(1, 7):
        _, x, y = load(db, month)
        train_x.extend(x)
        train_y.extend(y)
    model = make_pipeline(
        DictVectorizer(),
        LogisticRegression(class_weight="balanced", max_iter=200),
    )
    model.fit(train_x, train_y)

    for month in (7, 8):
        rows, features, labels = load(db, month)
        prior_buyers = [i for i, row in enumerate(rows) if row[5] > 0]
        recent = sorted(prior_buyers, key=lambda i: (rows[i][4], -rows[i][5], rows[i][0]))
        frequent = sorted(prior_buyers, key=lambda i: (-rows[i][5], rows[i][4], rows[i][0]))
        model_ranking = np.argsort(-model.predict_proba(features)[:, 1], kind="stable")

        for label, ranking in (
            ("Recent", recent), ("Frequent", frequent), ("Model", model_ranking)
        ):
            recipients = ranking[:500]
            hits = int(labels[recipients].sum())
            print(f"{month:02d} {label}: {hits}/{len(recipients)} matched")
