
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

file = DATA / "quality_review_queue.csv"
df = pd.read_csv(file)

print("\nSYNAPSE QUALITY REVIEW VALIDATION")
print("=" * 45)

print("Total reviewed records:", len(df))

print("\nReview status:")
print(df["quality_review_status"].value_counts(dropna=False))

# Check verified labels
labels = pd.to_numeric(df["verified_label"], errors="coerce")
valid = labels.isin([0, 1, 2])

print("\nValid verified labels:", valid.sum())
print("Missing or invalid labels:", (~valid).sum())

# Compare old and new labels
changed = valid & (labels != df["review_label"])

print("\nOriginal label distribution:")
print(df["review_label"].value_counts().sort_index())

print("\nVerified label distribution:")
print(labels.value_counts().sort_index())

print("\nLabels changed:", changed.sum())

if changed.any():
    print("\nChanged examples:")
    print(
        df.loc[
            changed,
            ["problem_id", "mechanism_id", "review_label"]
        ].assign(
            verified_label=labels.loc[changed].astype(int)
        ).to_string(index=False)
    )

if not valid.all():
    print("\nWARNING: Some verified labels are missing or invalid.")

print("\nVALIDATION COMPLETE")
