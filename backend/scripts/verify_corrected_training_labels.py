
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

files = [
    "train_pairs_corrected.csv",
    "validation_pairs_corrected.csv"
]

for filename in files:
    df = pd.read_csv(DATA / filename)

    print("\n" + "=" * 55)
    print("DATASET:", filename)
    print("=" * 55)

    print("Total records:", len(df))

    print("\nLabel distribution:")
    print(df["review_label"].value_counts().sort_index())

    if "label_verified" in df.columns:
        verified = (
            df["label_verified"]
            .astype(str)
            .str.lower()
            .eq("true")
        )

        print("\nVerified records:", verified.sum())
        print("Unverified records:", (~verified).sum())

        print("\nVerified label distribution:")
        print(
            df.loc[verified, "review_label"]
            .value_counts()
            .sort_index()
        )

    print("\nMissing labels:",
          df["review_label"].isna().sum())

print("\nVERIFICATION COMPLETE")
