import argparse
import sqlite3
from pathlib import Path

import numpy as np
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, precision_recall_curve
from sklearn.metrics import precision_recall_fscore_support
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


folder = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description="Evaluate a repurchase score cutoff.")
parser.add_argument("database", nargs="?", type=Path, default=folder / "olist.db")
args = parser.parse_args()
snapshot_file = folder / "build_snapshots.sql"
snapshot_sql = snapshot_file.read_text()

june_start = "CREATE TABLE june_snapshot AS"
june_end = "SELECT COUNT(*) AS shoppers"
if june_start not in snapshot_sql or june_end not in snapshot_sql:
    raise SystemExit("Save the corrected build_snapshots.sql first.")

june_query = snapshot_sql.split(june_start, 1)[1].split(june_end, 1)[0]
may_query = june_query.replace("2018-06-01", "2018-05-01")

columns = "days_since_last_order, orders_in_last_90_days, item_spending, repurchased"


def load_snapshot(db, table):
    rows = db.execute(f"SELECT {columns} FROM {table}").fetchall()
    data = np.asarray(rows, dtype=float)
    return data[:, :3], data[:, 3].astype(int)


with sqlite3.connect(f"{args.database.resolve().as_uri()}?mode=ro", uri=True) as db:
    db.execute("CREATE TEMP TABLE may_snapshot AS " + may_query)
    X_train, y_train = load_snapshot(db, "may_snapshot")
    X_validation, y_validation = load_snapshot(db, "june_snapshot")
    X_test, y_test = load_snapshot(db, "july_snapshot")

print(f"May training: {len(y_train)} shoppers, {y_train.sum()} repeat buyers")
print(f"June validation: {len(y_validation)} shoppers, {y_validation.sum()} repeat buyers")
print(f"July test: {len(y_test)} shoppers, {y_test.sum()} repeat buyers")

model = make_pipeline(
    SimpleImputer(strategy="median"),
    StandardScaler(),
    LogisticRegression(class_weight="balanced"),
)
model.fit(X_train, y_train)

# Choose the cutoff using June only. Break ties in favor of the higher cutoff.
june_scores = model.predict_proba(X_validation)[:, 1]
precision, recall, thresholds = precision_recall_curve(y_validation, june_scores)
candidates = zip(precision[:-1], recall[:-1], thresholds)
best_f1, chosen_cutoff = max(
    (2 * p * r / (p + r) if p + r else 0.0, cutoff)
    for p, r, cutoff in candidates
)
print(f"\nJune chosen cutoff: {chosen_cutoff:.6f} (F1: {best_f1:.4f})")

july_scores = model.predict_proba(X_test)[:, 1]
for name, cutoff in [("Default", 0.50), ("June-tuned", chosen_cutoff)]:
    predicted = (july_scores >= cutoff).astype(int)
    p, r, f1, _ = precision_recall_fscore_support(
        y_test, predicted, average="binary", zero_division=0
    )
    _, false_alarms, missed, caught = confusion_matrix(
        y_test, predicted, labels=[0, 1]
    ).ravel()

    print(f"\n{name} cutoff ({cutoff:.6f}) on July")
    print(f"Precision: {p:.2%} | Recall: {r:.2%} | F1: {f1:.4f}")
    print(f"Repeat buyers caught: {caught} | Missed: {missed} | False alarms: {false_alarms}")
