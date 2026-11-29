
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SOURCE = DATA / "robotics_generalization_review.csv"
OUTPUT = DATA / "robotics_generalization_review_queue.csv"

if not SOURCE.exists():
    raise FileNotFoundError(f"Missing file: {SOURCE}")

df = pd.read_csv(SOURCE, dtype=str).fillna("")

required = {
    "query",
    "index_version",
    "rank",
    "mechanism_name",
    "cosine_similarity"
}

missing = required - set(df.columns)
if missing:
    raise ValueError(f"Missing columns: {sorted(missing)}")

if len(df) != 50:
    raise ValueError(f"Expected 50 results, found {len(df)}")

if df["query"].nunique() != 5:
    raise ValueError("Expected five distinct robotics queries")

versions = {"50_mechanisms", "60_mechanisms"}

if set(df["index_version"]) != versions:
    raise ValueError("Unexpected index versions")

df["rank"] = pd.to_numeric(df["rank"], errors="raise")

for (query, version), group in df.groupby(
    ["query", "index_version"]
):
    if sorted(group["rank"].tolist()) != [1, 2, 3, 4, 5]:
        raise ValueError(
            f"Invalid ranks for {query}, {version}"
        )

# Reset review fields without changing retrieval results.
df["verified_relevance"] = ""
df["scientific_review_notes"] = ""
df["review_status"] = "pending_review"

df = df.sort_values(
    ["query", "index_version", "rank"]
)

df.to_csv(OUTPUT, index=False)

print("\nSYNAPSE ROBOTICS GENERALIZATION REVIEW")
print("=" * 55)

print("Total recommendations:", len(df))
print("Distinct queries:", df["query"].nunique())

print("\nResults by index:")
print(df["index_version"].value_counts())

print("\nPending reviews:", len(df))
print("Saved:", OUTPUT)

print("\nSTEP 10.16.35 COMPLETE")
