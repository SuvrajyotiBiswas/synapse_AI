
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

review = pd.read_csv(DATA / "training_label_review_sample.csv")

required = [
    "dataset_source",
    "problem_id",
    "mechanism_id",
    "verified_label"
]

assert all(c in review.columns for c in required), \
    "Missing required columns"

review["verified_label"] = pd.to_numeric(
    review["verified_label"], errors="raise"
).astype(int)

assert review["verified_label"].isin([0, 1, 2]).all()

keys = ["problem_id", "mechanism_id"]

for source in ["train", "validation"]:

    original = DATA / f"{source}_pairs.csv"
    output = DATA / f"{source}_pairs_corrected.csv"

    df = pd.read_csv(original)

    selected = review[
        review["dataset_source"] == source
    ][keys + ["verified_label"]].copy()

    assert not selected.duplicated(keys).any(), \
        "Duplicate reviewed pairs"

    df = df.merge(
        selected,
        on=keys,
        how="left",
        validate="one_to_one"
    )

    corrected = df["verified_label"].notna()

    changes = (
        corrected &
        (df["review_label"] != df["verified_label"])
    ).sum()

    df.loc[corrected, "review_label"] = (
        df.loc[corrected, "verified_label"].astype(int)
    )

    df["review_label"] = df["review_label"].astype(int)

    df["label_verified"] = corrected

    df.to_csv(output, index=False)

    print(f"\n{source.upper()}")
    print("Total records:", len(df))
    print("Reviewed records:", corrected.sum())
    print("Labels changed:", changes)
    print("Saved:", output)

print("\nCORRECTED DATASETS CREATED")
