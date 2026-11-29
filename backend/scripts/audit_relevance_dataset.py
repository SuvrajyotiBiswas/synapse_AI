
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

files = [
    "train_pairs.csv",
    "validation_pairs.csv",
    "test_pairs.csv"
]

columns = [
    "shared_principle",
    "proposed_transfer",
    "data_provenance"
]

for filename in files:
    path = DATA / filename
    df = pd.read_csv(path)

    print(f"\n{'=' * 55}")
    print("DATASET:", filename)
    print("Total records:", len(df))

    print("\nLABEL DISTRIBUTION:")
    print(df["review_label"].value_counts().sort_index())

    print("\nMISSING OPTIONAL FIELDS:")
    for col in columns:
        if col in df.columns:
            missing = df[col].isna().sum()
            print(f"{col}: {missing}/{len(df)}")
        else:
            print(f"{col}: COLUMN NOT PRESENT")

    print("\nSYNTHETIC CONTENT:")
    for col in ["problem_text", "mechanism_text"]:
        count = df[col].fillna("").str.contains(
            "synthetic|illustrative",
            case=False,
            regex=True
        ).sum()
        print(f"{col}: {count}/{len(df)}")

    print("\nDUPLICATE PAIRS:")
    print(df.duplicated(
        subset=["problem_text", "mechanism_text"]
    ).sum())

print("\nDATASET AUDIT COMPLETE")
