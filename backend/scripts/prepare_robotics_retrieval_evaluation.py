
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SOURCE = DATA / "retrieval_50_vs_60_comparison.csv"
OUTPUT = DATA / "robotics_retrieval_review.csv"

if not SOURCE.exists():
    raise FileNotFoundError(f"Missing file: {SOURCE}")

df = pd.read_csv(SOURCE, dtype=str).fillna("")

required = {
    "domain", "query", "index_version",
    "rank", "mechanism_name", "cosine_similarity"
}

missing = required - set(df.columns)
if missing:
    raise ValueError(f"Missing columns: {sorted(missing)}")

robotics = df[
    df["domain"].str.strip().eq("Robotics")
].copy()

if len(robotics) != 10:
    raise ValueError(
        f"Expected 10 robotics results, found {len(robotics)}"
    )

robotics["rank"] = pd.to_numeric(
    robotics["rank"], errors="raise"
)

for version in ["50_mechanisms", "60_mechanisms"]:
    ranks = sorted(
        robotics.loc[
            robotics["index_version"] == version, "rank"
        ].tolist()
    )
    if ranks != [1, 2, 3, 4, 5]:
        raise ValueError(f"Invalid ranks for {version}")

# Blank review fields: no automatic scientific judgments
robotics["verified_relevance"] = ""
robotics["scientific_review_notes"] = ""
robotics["review_status"] = "pending_review"

robotics = robotics.sort_values(
    ["index_version", "rank"]
)

robotics.to_csv(OUTPUT, index=False)

print("\nSYNAPSE ROBOTICS RETRIEVAL EVALUATION")
print("=" * 55)

print("Total results:", len(robotics))
print("Unique mechanisms:",
      robotics["mechanism_name"].nunique())

print("\nResults by index:")
print(robotics["index_version"].value_counts())

print("\nPending reviews:", len(robotics))
print("Saved:", OUTPUT)

print("\nSTEP 10.16.31 COMPLETE")
