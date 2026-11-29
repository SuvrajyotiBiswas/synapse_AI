
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

source = DATA / "validation_pairs_corrected.csv"
output = DATA / "remaining_validation_review.csv"

df = pd.read_csv(source)

verified = (
    df["label_verified"]
    .astype(str)
    .str.strip()
    .str.lower()
    .eq("true")
)

review = df.loc[~verified].copy()
review.insert(0, "validation_row_id", review.index)

review["verified_label"] = pd.NA
review["quality_review_status"] = "pending"
review["quality_review_notes"] = ""

review.to_csv(output, index=False)

print("\nSYNAPSE VALIDATION REVIEW")
print("=" * 45)
print("Total validation records:", len(df))
print("Already verified:", int(verified.sum()))
print("Remaining to review:", len(review))

print("\nOriginal label distribution:")
print(review["review_label"].value_counts().sort_index())

print("\nFile saved:", output)
print("REVIEW FILE CREATED")
