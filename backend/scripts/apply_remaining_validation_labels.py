
from pathlib import Path
import pandas as pd

# -----------------------------------------
# 1. FILE PATHS
# -----------------------------------------

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SOURCE = DATA / "validation_pairs_corrected.csv"
REVIEW = DATA / "remaining_validation_review_assessed.csv"
OUTPUT = DATA / "validation_pairs_fully_reviewed.csv"

# -----------------------------------------
# 2. LOAD DATA
# -----------------------------------------

validation = pd.read_csv(SOURCE)
review = pd.read_csv(REVIEW)

required = [
    "validation_row_id",
    "problem_text",
    "mechanism_text",
    "verified_label",
    "quality_review_status"
]

missing = set(required) - set(review.columns)
if missing:
    raise ValueError(f"Missing columns: {missing}")

# -----------------------------------------
# 3. SELECT APPROVED LABELS
# -----------------------------------------

approved = review[
    review["quality_review_status"]
    .astype(str)
    .str.strip()
    .str.lower()
    .eq("reviewed")
].copy()

print("\nSYNAPSE VALIDATION LABEL UPDATE")
print("=" * 50)

print("Total review records:", len(review))
print("Approved records:", len(approved))
print("Pending records:", len(review) - len(approved))

# -----------------------------------------
# 4. VALIDATE APPROVED RECORDS
# -----------------------------------------

if approved["validation_row_id"].duplicated().any():
    raise ValueError("Duplicate validation row IDs")

updates = []

for row in approved.itertuples(index=False):

    idx = int(row.validation_row_id)

    if idx < 0 or idx >= len(validation):
        raise ValueError(f"Invalid row ID: {idx}")

    original = validation.iloc[idx]

    if (
        str(original["problem_text"]) != str(row.problem_text)
        or str(original["mechanism_text"]) != str(row.mechanism_text)
    ):
        raise ValueError(f"Text mismatch at row {idx}")

    if pd.isna(row.verified_label):
        raise ValueError(f"Missing label at row {idx}")

    label = int(row.verified_label)

    if label not in [0, 1, 2]:
        raise ValueError(f"Invalid label at row {idx}")

    updates.append((idx, label))

# -----------------------------------------
# 5. APPLY APPROVED LABELS
# -----------------------------------------

updated = validation.copy()

for idx, label in updates:
    updated.loc[idx, "review_label"] = label
    updated.loc[idx, "label_verified"] = True

# -----------------------------------------
# 6. SAVE NEW DATASET
# -----------------------------------------

updated.to_csv(OUTPUT, index=False)

verified = (
    updated["label_verified"]
    .astype(str)
    .str.lower()
    .eq("true")
)

print("\nUpdated validation dataset:", OUTPUT)

print("\nVerified records:", int(verified.sum()))
print("Unverified records:", int((~verified).sum()))

print("\nUpdated label distribution:")
print(updated["review_label"].value_counts().sort_index())

print("\nSTEP 9.10 COMPLETE")
