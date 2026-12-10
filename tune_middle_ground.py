from pathlib import Path
from runpy import run_path

from sklearn.metrics import confusion_matrix, precision_recall_fscore_support

original_script = Path(__file__).with_name("tune_threshold.py")
experiment = run_path(str(original_script), run_name="__main__")

candidates = zip(
    experiment["precision"][:-1],
    experiment["recall"][:-1],
    experiment["thresholds"],
)
june_precision, june_recall, cutoff = max(
    (precision, recall, threshold)
    for precision, recall, threshold in candidates
    if recall >= 0.30
)

y_test = experiment["y_test"]
predictions = (experiment["july_scores"] >= cutoff).astype(int)
precision, recall, f1, _ = precision_recall_fscore_support(
    y_test, predictions, average="binary", zero_division=0
)
_, false_alarms, missed, caught = confusion_matrix(
    y_test, predictions, labels=[0, 1]
).ravel()

print(f"\nJune middle-ground cutoff: {cutoff:.6f}")
print(f"June precision: {june_precision:.2%} | June recall: {june_recall:.2%}")
print("\nMiddle-ground cutoff on July")
print(f"Precision: {precision:.2%} | Recall: {recall:.2%} | F1: {f1:.4f}")
print(f"Repeat buyers caught: {caught} | Missed: {missed} | False alarms: {false_alarms}")
