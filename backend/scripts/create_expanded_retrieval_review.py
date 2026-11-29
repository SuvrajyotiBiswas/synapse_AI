
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SOURCE = DATA / "expanded_retrieval_comparison.csv"
OUTPUT = DATA / "expanded_retrieval_review_queue.csv"

df = pd.read_csv(SOURCE, dtype=str).fillna("")

required = {
    "domain", "query", "index_version",
    "rank", "mechanism_name", "cosine_similarity"
}

missing = required - set(df.columns)
if missing:
    raise ValueError(f"Missing columns: {sorted(missing)}")

if df.empty:
    raise ValueError("Comparison file is empty")

# Preserve all original and expanded results.
review = df.copy()

# Human-review fields.
review["verified_relevance"] = ""
review["scientific_review_notes"] = ""
review["review_status"] = "pending_review"

# Relevance scale:
# 0 = Not relevant
# 1 = Partially relevant
# 2 = Strongly relevant

review.to_csv(OUTPUT, index=False)

print("\nSYNAPSE EXPANDED RETRIEVAL REVIEW")
print("=" * 55)

print("Total retrieval results:", len(review))
print("\nResults by index:")
print(review["index_version"].value_counts())

print("\nResults by domain:")
print(review.groupby("domain").size())

print("\nPending reviews:", len(review))
print("Saved:", OUTPUT)

print("\nSTEP 10.16.19 COMPLETE")
