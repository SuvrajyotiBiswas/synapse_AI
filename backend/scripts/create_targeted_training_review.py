
from pathlib import Path
import pandas as pd

# -----------------------------------------
# 1. PATHS
# -----------------------------------------

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

INPUT = DATA / "train_pairs_corrected.csv"
OUTPUT = DATA / "targeted_training_review.csv"

SEED = 42

# Target 150 records
TARGETS = {
    0: 30,
    1: 30,
    2: 90
}

# -----------------------------------------
# 2. LOAD DATA
# -----------------------------------------

df = pd.read_csv(INPUT)

required = [
    "problem_text",
    "mechanism_text",
    "review_label",
    "label_verified"
]

missing = set(required) - set(df.columns)

if missing:
    raise ValueError(f"Missing columns: {missing}")

# -----------------------------------------
# 3. SELECT UNVERIFIED RECORDS
# -----------------------------------------

verified = (
    df["label_verified"]
    .astype(str)
    .str.lower()
    .eq("true")
)

unverified = df.loc[~verified].copy()

print("Total training records:", len(df))
print("Already verified:", int(verified.sum()))
print("Unverified records:", len(unverified))

# Preserve original row position for updates
unverified["training_row_id"] = unverified.index

# -----------------------------------------
# 4. SAMPLE BY CLASS
# -----------------------------------------

samples = []

for label, target in TARGETS.items():

    group = unverified[
        unverified["review_label"] == label
    ]

    count = min(target, len(group))

    selected = group.sample(
        n=count,
        random_state=SEED
    )

    samples.append(selected)

    print(
        f"Class {label}: selected {count} "
        f"out of {len(group)}"
    )

review = pd.concat(
    samples,
    ignore_index=True
)

# -----------------------------------------
# 5. ADD REVIEW COLUMNS
# -----------------------------------------

review["verified_label"] = pd.NA
review["quality_review_status"] = "pending"
review["quality_review_notes"] = ""

# -----------------------------------------
# 6. ARRANGE COLUMNS
# -----------------------------------------

preferred = [
    "training_row_id",
    "problem_id",
    "mechanism_id",
    "problem_text",
    "mechanism_text",
    "review_label",
    "verified_label",
    "quality_review_status",
    "quality_review_notes",
    "shared_principle",
    "proposed_transfer",
    "data_provenance"
]

columns = [
    c for c in preferred if c in review.columns
]

remaining = [
    c for c in review.columns if c not in columns
]

review = review[columns + remaining]

# -----------------------------------------
# 7. SAVE DATASET
# -----------------------------------------

review.to_csv(
    OUTPUT,
    index=False
)

print("\nTARGETED TRAINING REVIEW")
print("=" * 50)

print("Total selected:", len(review))

print("\nOriginal label distribution:")
print(
    review["review_label"]
    .value_counts()
    .sort_index()
)

print("\nReview file saved:")
print(OUTPUT)

print("\nREVIEW DATASET CREATED")
