
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

df = pd.read_csv(DATA / "training_label_review_sample.csv")

df["review_label"] = pd.to_numeric(
    df["review_label"], errors="raise"
).astype(int)

df["verified_label"] = pd.to_numeric(
    df["verified_label"], errors="raise"
).astype(int)

print("\nSYNAPSE LABEL DISAGREEMENT ANALYSIS")
print("=" * 45)

for source in ["train", "validation"]:
    subset = df[df["dataset_source"] == source]

    print(f"\nDATASET: {source.upper()}")
    print("Records:", len(subset))

    print("\nOriginal vs verified labels:")
    print(pd.crosstab(
        subset["review_label"],
        subset["verified_label"],
        rownames=["Original"],
        colnames=["Verified"]
    ))

    changed = subset[
        subset["review_label"] != subset["verified_label"]
    ]

    print("\nLabels changed:", len(changed))
    print("Disagreement rate:", round(
        len(changed) / len(subset) * 100, 2
    ), "%")

changed_all = df[
    df["review_label"] != df["verified_label"]
].copy()

output = DATA / "training_label_disagreements.csv"
changed_all.to_csv(output, index=False)

print("\nTotal disagreements:", len(changed_all))
print("Saved:", output)
print("\nANALYSIS COMPLETE")
