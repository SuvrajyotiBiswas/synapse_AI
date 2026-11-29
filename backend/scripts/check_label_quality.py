
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

files = [
    "train_pairs.csv",
    "validation_pairs.csv",
    "test_pairs.csv",
    "test_pairs_verified.csv",
    "quality_review_queue.csv",
]

for filename in files:
    path = DATA / filename

    print("\n" + "=" * 50)
    print("DATASET:", filename)

    if not path.exists():
        print("File not found")
        continue

    df = pd.read_csv(path)
    print("Total records:", len(df))

    for col in ["review_label", "verified_label"]:
        if col in df.columns:
            print(f"\n{col} distribution:")
            print(df[col].value_counts(dropna=False).sort_index())

    for col in ["review_status", "quality_review_status"]:
        if col in df.columns:
            print(f"\n{col} distribution:")
            print(df[col].value_counts(dropna=False))

    if "data_provenance" in df.columns:
        print("\nData provenance:")
        print(df["data_provenance"].value_counts(dropna=False))

    print("\nColumns:", df.columns.tolist())

print("\nLABEL QUALITY AUDIT COMPLETE")
