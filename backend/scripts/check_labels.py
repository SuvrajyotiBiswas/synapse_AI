
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
FILE = BASE / "data" / "processed" / "review_sample.csv"

df = pd.read_csv(
    FILE,
    dtype=str,
    keep_default_na=False
)

valid_labels = ["0", "1", "2"]

reviewed = df[
    (df["review_status"] == "reviewed")
    & df["review_label"].isin(valid_labels)
]

pending = len(df) - len(reviewed)

print("\nSYNAPSE LABEL VERIFICATION")
print("=" * 45)

print("Total examples:", len(df))
print("Reviewed:", len(reviewed))
print("Pending or invalid:", pending)

print("\nLabel distribution:")
print(
    reviewed["review_label"]
    .value_counts()
    .reindex(valid_labels, fill_value=0)
    .to_string()
)

print("\nUnique reviewed problems:",
      reviewed["problem_id"].nunique())

print("\nUnique reviewed mechanisms:",
      reviewed["mechanism_id"].nunique())

if len(reviewed) >= 100:
    print("\nREADY FOR INITIAL DATA SPLITTING")
else:
    print("\nReview at least 100 examples first.")
