import sqlite3

import numpy as np
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, confusion_matrix, f1_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

columns = "days_since_last_order, orders_in_last_90_days, item_spending, repurchased"

with sqlite3.connect("file:olist.db?mode=ro", uri=True) as db:
    june = np.array(db.execute(f"SELECT {columns} FROM june_snapshot").fetchall(), dtype=float)
    july = np.array(db.execute(f"SELECT {columns} FROM july_snapshot").fetchall(), dtype=float)

X_train, y_train = june[:, :3], june[:, 3].astype(int)
X_test, y_test = july[:, :3], july[:, 3].astype(int)

model = make_pipeline(
    SimpleImputer(strategy="median"),
    StandardScaler(),
    LogisticRegression(class_weight="balanced"),
)
model.fit(X_train, y_train)

baseline = np.full_like(y_test, np.bincount(y_train).argmax())
predictions = model.predict(X_test)
scores = model.predict_proba(X_test)[:, 1]

print(f"Baseline F1: {f1_score(y_test, baseline):.4f}")
print(f"Model F1: {f1_score(y_test, predictions):.4f}")
print(f"Model average precision: {average_precision_score(y_test, scores):.4f}")
print("Model confusion matrix:")
print(confusion_matrix(y_test, predictions, labels=[0, 1]))

