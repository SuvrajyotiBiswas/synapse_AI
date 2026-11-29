
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

TRAIN_FILE = DATA / "train_pairs_corrected.csv"
REVIEW_FILE = DATA / "targeted_training_review.csv"
OUTPUT_FILE = DATA / "train_pairs_targeted_corrected.csv"

train = pd.read_csv(TRAIN_FILE)
review = pd.read_csv(REVIEW_FILE)

required = [
    "training_row_id",
    "verified_label",
    "quality_review_status",
    "problem_text",
    "mechanism_text"
]

missing = set(required) - set(review.columns)
if missing:
    raise ValueError(f"Missing columns: {missing}")

# Only apply human-approved records
approved = review[
    review["quality_review_status"]
    .astype(str)
    .str.strip()
    .str.lower()
    .eq("reviewed")
].copy()

print("Total review records:", len(review))
print("Human-approved records:", len(approved))
print("Pending records:", len(review) - len(approved))

if approved.empty:
    print(
        "\nNo human-approved records found."
        "\nTraining data will remain unchanged."
    )
    raise SystemExit(0)

if approved["training_row_id"].duplicated().any():
    raise ValueError("Duplicate training row IDs")

for row in approved.itertuples(index=False):
    idx = int(row.training_row_id)

    if idx < 0 or idx >= len(train):
        raise ValueError(f"Invalid training row ID: {idx}")

    if (
        str(train.loc[idx, "problem_text"]) != str(row.problem_text)
        or str(train.loc[idx, "mechanism_text"]) != str(row.mechanism_text)
    ):
        raise ValueError(f"Text mismatch at row {idx}")

    label = int(row.verified_label)

    if label not in [0, 1, 2]:
        raise ValueError(f"Invalid label at row {idx}")

    train.loc[idx, "review_label"] = label
    train.loc[idx, "label_verified"] = True

train.to_csv(OUTPUT_FILE, index=False)

print("\nUpdated training dataset saved:")
print(OUTPUT_FILE)

print("\nNew label distribution:")
print(train["review_label"].value_counts().sort_index())

print("\nSTEP 9.5 COMPLETE")
