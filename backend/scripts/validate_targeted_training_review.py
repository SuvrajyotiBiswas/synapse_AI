
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

FILE = DATA / "targeted_training_review.csv"
SOURCE = DATA / "train_pairs_corrected.csv"

review = pd.read_csv(FILE)
train = pd.read_csv(SOURCE)

required = [
    "training_row_id",
    "review_label",
    "verified_label",
    "quality_review_status",
    "quality_review_notes"
]

missing = set(required) - set(review.columns)
if missing:
    raise ValueError(f"Missing columns: {missing}")

print("\nSYNAPSE TARGETED REVIEW VALIDATION")
print("=" * 50)

print("Review records:", len(review))

if len(review) != 150:
    raise ValueError("Expected 150 review records")

if review["training_row_id"].isna().any():
    raise ValueError("Missing training row IDs")

if review["training_row_id"].duplicated().any():
    raise ValueError("Duplicate training row IDs")

ids = pd.to_numeric(
    review["training_row_id"],
    errors="raise"
)

if not (ids % 1 == 0).all():
    raise ValueError("Non-integer training row IDs")

ids = ids.astype(int)

if not ids.between(0, len(train) - 1).all():
    raise ValueError("Training row ID out of range")

labels = pd.to_numeric(
    review["verified_label"],
    errors="raise"
)

if labels.isna().any():
    raise ValueError("Missing assessed labels")

if not labels.isin([0, 1, 2]).all():
    raise ValueError("Invalid assessed labels")

# Ensure the reviewed rows match the source dataset
for column in ["problem_text", "mechanism_text"]:
    if column not in review.columns:
        raise ValueError(f"Missing {column}")

    original = train.iloc[ids.to_numpy()][column]
    original = original.reset_index(drop=True)

    reviewed = review[column].reset_index(drop=True)

    if not original.equals(reviewed):
        raise ValueError(
            f"{column} does not match source training data"
        )

status = review["quality_review_status"].fillna("")

print("\nReview status distribution:")
print(status.value_counts())

print("\nAI-assessed label distribution:")
print(labels.value_counts().sort_index())

original_labels = pd.to_numeric(
    review["review_label"],
    errors="raise"
)

changed = (original_labels != labels).sum()

print("\nProposed label changes:", changed)

notes_missing = (
    review["quality_review_notes"]
    .fillna("")
    .astype(str)
    .str.strip()
    .eq("")
    .sum()
)

print("Missing review notes:", notes_missing)

if notes_missing:
    raise ValueError("Some review notes are missing")

if not status.eq("ai_review_pending_human").all():
    raise ValueError(
        "Unexpected review status: check human-review flags"
    )

print("\nVALIDATION PASSED")
print("AI assessments are pending human verification.")
print("Original training data remains unchanged.")
