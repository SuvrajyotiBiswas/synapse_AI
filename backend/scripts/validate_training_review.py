
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / "data" / "processed" / "training_label_review_sample.csv"

df = pd.read_csv(FILE)

print("\nSYNAPSE TRAINING REVIEW VALIDATION")
print("=" * 45)

labels = pd.to_numeric(df["verified_label"], errors="coerce")
status = df["quality_review_status"].astype(str).str.strip().str.lower()

valid = labels.isin([0, 1, 2]) & status.eq("reviewed")

print("Total records:", len(df))
print("Valid reviewed records:", valid.sum())
print("Incomplete or invalid records:", (~valid).sum())

print("\nOriginal labels:")
print(df["review_label"].value_counts().sort_index())

print("\nVerified labels:")
print(labels.value_counts(dropna=False).sort_index())

changed = valid & labels.ne(df["review_label"])

print("\nLabels changed:", changed.sum())

print("\nChanges by dataset:")
print(pd.crosstab(
    df.loc[changed, "dataset_source"],
    df.loc[changed, "review_label"]
))

if valid.all():
    print("\nREVIEW VALIDATION COMPLETE")
else:
    print("\nREVIEW INCOMPLETE - check remaining records")
