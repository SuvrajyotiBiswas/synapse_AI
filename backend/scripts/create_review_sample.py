
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data" / "processed"

source = DATA / "training_candidates.csv"
output = DATA / "review_sample.csv"

df = pd.read_csv(
    source,
    dtype=str,
    keep_default_na=False
)

required = {
    "problem_id",
    "mechanism_id",
    "problem_text",
    "mechanism_text"
}

if not required.issubset(df.columns):
    raise ValueError(
        f"Missing columns: {required - set(df.columns)}"
    )

df = df[
    df["problem_text"].str.strip().ne("")
    & df["mechanism_text"].str.strip().ne("")
]

# Reproducible random sample
sample = df.sample(
    n=min(300, len(df)),
    random_state=42
).copy()

sample["review_label"] = ""
sample["review_status"] = "pending"
sample["reviewer_notes"] = ""

sample.to_csv(output, index=False)

print("Review sample created:", len(sample))
print("Saved:", output)
