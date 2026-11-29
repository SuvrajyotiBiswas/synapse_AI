
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SOURCE = DATA / "robotics_retrieval_review_preliminary.csv"
OUTPUT = DATA / "robotics_retrieval_evaluation.csv"

if not SOURCE.exists():
    raise FileNotFoundError(f"Missing file: {SOURCE}")

df = pd.read_csv(SOURCE, dtype=str).fillna("")

required = {
    "domain", "index_version", "rank",
    "verified_relevance", "review_status"
}

missing = required - set(df.columns)
if missing:
    raise ValueError(f"Missing columns: {sorted(missing)}")

df["relevance"] = pd.to_numeric(
    df["verified_relevance"], errors="coerce"
)

if df["relevance"].isna().any():
    raise ValueError("Some relevance labels are missing or invalid")

if not df["relevance"].isin([0, 1, 2]).all():
    raise ValueError("Labels must be 0, 1, or 2")

df["rank"] = pd.to_numeric(df["rank"], errors="raise")

results = []

for version, group in df.groupby("index_version"):
    group = group.sort_values("rank")

    if len(group) != 5 or group["rank"].tolist() != [1, 2, 3, 4, 5]:
        raise ValueError(f"Invalid ranking for {version}")

    precision = (group["relevance"] >= 1).mean()
    strong = (group["relevance"] == 2).mean()

    results.append({
        "index_version": version,
        "precision_at_5": round(precision, 4),
        "strong_relevance_at_5": round(strong, 4)
    })

report = pd.DataFrame(results)
report.to_csv(OUTPUT, index=False)

print("\nSYNAPSE ROBOTICS RETRIEVAL EVALUATION")
print("=" * 55)

print("\nRESULTS")
print(report.to_string(index=False))

print("\nPERCENTAGE RESULTS")
percentage = report.copy()
percentage["precision_at_5"] *= 100
percentage["strong_relevance_at_5"] *= 100
print(percentage.to_string(index=False))

pending = (
    df["review_status"].str.strip().str.lower()
    == "pending_review"
).sum()

print("\nPreliminary/pending reviews:", pending)
print("Saved:", OUTPUT)
print("\nSTEP 10.16.33 COMPLETE")
