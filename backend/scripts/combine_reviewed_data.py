
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data" / "processed"

files = [
    DATA / "review_sample.csv",
    DATA / "additional_review_sample.csv"
]

tables = []

for file in files:
    df = pd.read_csv(
        file,
        dtype=str,
        keep_default_na=False
    )

    df = df[
        (df["review_status"].str.strip().str.lower() == "reviewed")
        & df["review_label"].isin(["0", "1", "2"])
    ].copy()

    tables.append(df)

combined = pd.concat(
    tables,
    ignore_index=True
)

combined = combined.drop_duplicates(
    subset=["problem_id", "mechanism_id"]
)

output = DATA / "reviewed_pairs.csv"

combined.to_csv(output, index=False)

print("Total reviewed pairs:", len(combined))
print("\nLabel distribution:")
print(combined["review_label"].value_counts())
print("Saved:", output)

if combined["review_label"].nunique() < 2:
    print(
        "WARNING: Need at least two distinct labels "
        "before contrastive model training."
    )
