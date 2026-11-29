
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

test = pd.read_csv(DATA / "test_pairs.csv")
review = pd.read_csv(DATA / "quality_review_queue.csv")

keys = ["problem_id", "mechanism_id"]

# Ensure review IDs are unique
assert not review.duplicated(keys).any(), "Duplicate review IDs found"
assert not test.duplicated(keys).any(), "Duplicate test IDs found"

# Require completed reviews and valid labels
assert review["quality_review_status"].eq("reviewed").all()

labels = pd.to_numeric(
    review["verified_label"], errors="coerce"
)

assert labels.isin([0, 1, 2]).all(), "Invalid verified labels"

review["verified_label"] = labels.astype(int)

# Join reviewed labels to the original test dataset
corrected = test.merge(
    review[keys + ["verified_label"]],
    on=keys,
    how="left",
    validate="one_to_one"
)

assert len(corrected) == len(test)
assert corrected["verified_label"].notna().sum() == len(review)

# Preserve original labels for comparison
corrected["original_review_label"] = corrected["review_label"]

# Replace labels only where verified
mask = corrected["verified_label"].notna()

corrected.loc[mask, "review_label"] = (
    corrected.loc[mask, "verified_label"].astype(int)
)

corrected["review_label"] = corrected["review_label"].astype(int)

output = DATA / "test_pairs_verified.csv"
corrected.to_csv(output, index=False)

print("\nSYNAPSE VERIFIED DATASET")
print("=" * 45)
print("Total records:", len(corrected))
print("Verified records:", mask.sum())

print("\nCorrected label distribution:")
print(corrected["review_label"].value_counts().sort_index())

print("\nSaved:", output)
print("Original test_pairs.csv unchanged.")
