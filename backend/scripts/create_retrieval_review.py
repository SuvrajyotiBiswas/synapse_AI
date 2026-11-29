
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SOURCE = DATA / "retrieval_domain_test.csv"
OUTPUT = DATA / "retrieval_quality_review.csv"

df = pd.read_csv(SOURCE)

required = [
    "domain",
    "problem",
    "rank",
    "mechanism",
    "similarity_score"
]

missing = set(required) - set(df.columns)
if missing:
    raise ValueError(f"Missing columns: {missing}")

if df[required].isna().any().any():
    raise ValueError("Missing retrieval data")

if df.duplicated(["domain", "rank"]).any():
    raise ValueError("Duplicate domain/rank combinations")

# Review labels:
# 0 = Not relevant
# 1 = Partially relevant
# 2 = Strongly relevant

review = df.copy()

review["verified_label"] = pd.NA
review["review_status"] = "pending_human_review"
review["review_notes"] = ""

review.to_csv(OUTPUT, index=False)

print("\nSYNAPSE RETRIEVAL QUALITY REVIEW")
print("=" * 50)

print("Total retrieved results:", len(review))
print("Domains:", review["domain"].nunique())

print("\nResults per domain:")
print(review["domain"].value_counts())

print("\nReview file saved:", OUTPUT)
print("\nSTEP 10.6 COMPLETE")
