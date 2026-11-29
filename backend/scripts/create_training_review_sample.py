
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

samples = []

for filename, source in [
    ("train_pairs.csv", "train"),
    ("validation_pairs.csv", "validation"),
]:
    df = pd.read_csv(DATA / filename)

    required = [
        "problem_text",
        "mechanism_text",
        "review_label"
    ]

    df = df.dropna(subset=required).copy()
    df["review_label"] = df["review_label"].astype(int)

    for label in [0, 1, 2]:
        group = df[df["review_label"] == label]
        n = min(15, len(group))

        if n == 0:
            continue

        sample = group.sample(n=n, random_state=42).copy()
        sample["dataset_source"] = source
        samples.append(sample)

review = pd.concat(samples, ignore_index=True)

review["verified_label"] = pd.NA
review["quality_review_status"] = "pending"
review["quality_review_notes"] = ""

output = DATA / "training_label_review_sample.csv"
review.to_csv(output, index=False)

print("\nSYNAPSE TRAINING LABEL REVIEW")
print("=" * 45)
print("Total records:", len(review))

print("\nSamples by source and class:")
print(pd.crosstab(
    review["dataset_source"],
    review["review_label"]
))

print("\nSaved:", output)
