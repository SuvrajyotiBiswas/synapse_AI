
from pathlib import Path
import json
import numpy as np
import pandas as pd

# -----------------------------------------
# 1. PATHS
# -----------------------------------------

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SOURCE = DATA / "retrieval_quality_review.csv"
OUTPUT = DATA / "retrieval_quality_metrics.csv"
SUMMARY = DATA / "retrieval_quality_summary.json"

# -----------------------------------------
# 2. LOAD REVIEWED DATA
# -----------------------------------------

df = pd.read_csv(SOURCE)

required = [
    "domain",
    "problem",
    "rank",
    "mechanism",
    "verified_label",
    "review_status"
]

missing = set(required) - set(df.columns)

if missing:
    raise ValueError(f"Missing columns: {missing}")

if df[required].isna().any().any():
    raise ValueError("Some required values are missing")

df["verified_label"] = pd.to_numeric(
    df["verified_label"],
    errors="raise"
)

if not df["verified_label"].isin([0, 1, 2]).all():
    raise ValueError("Invalid relevance labels")

df["review_status"] = (
    df["review_status"]
    .astype(str)
    .str.strip()
    .str.lower()
)

pending = df[df["review_status"] != "reviewed"]

if not pending.empty:
    raise ValueError(
        f"{len(pending)} records still need human approval"
    )

if df.duplicated(["domain", "rank"]).any():
    raise ValueError("Duplicate domain/rank entries")

# -----------------------------------------
# 3. VALIDATE RETRIEVAL GROUPS
# -----------------------------------------

if len(df) != 25 or df["domain"].nunique() != 5:
    raise ValueError("Expected 25 records across 5 domains")

for domain, group in df.groupby("domain"):
    if sorted(group["rank"].astype(int).tolist()) != [1, 2, 3, 4, 5]:
        raise ValueError(
            f"Invalid top-5 ranking for {domain}"
        )

# -----------------------------------------
# 4. CALCULATE METRICS
# -----------------------------------------

results = []

for domain, group in df.groupby("domain", sort=False):

    group = group.sort_values("rank")

    labels = group["verified_label"].to_numpy()

    relevant = np.isin(labels, [1, 2])
    strong = labels == 2

    precision_at_5 = float(relevant.mean())
    strong_at_5 = float(strong.mean())

    reciprocal_ranks = [
        1 / int(rank)
        for rank, is_relevant in zip(
            group["rank"], relevant
        )
        if is_relevant
    ]

    reciprocal_rank = (
        max(reciprocal_ranks)
        if reciprocal_ranks else 0.0
    )

    results.append({
        "domain": domain,
        "total_results": len(group),
        "not_relevant": int((labels == 0).sum()),
        "partially_relevant": int((labels == 1).sum()),
        "strongly_relevant": int(strong.sum()),
        "precision_at_5": precision_at_5,
        "strong_relevance_at_5": strong_at_5,
        "reciprocal_rank": reciprocal_rank
    })

metrics = pd.DataFrame(results)

# -----------------------------------------
# 5. OVERALL METRICS
# -----------------------------------------

overall_precision = float(
    metrics["precision_at_5"].mean()
)

overall_strong = float(
    metrics["strong_relevance_at_5"].mean()
)

mean_reciprocal_rank = float(
    metrics["reciprocal_rank"].mean()
)

# -----------------------------------------
# 6. DISPLAY RESULTS
# -----------------------------------------

print("\nSYNAPSE RETRIEVAL QUALITY EVALUATION")
print("=" * 60)

print("Total reviewed records:", len(df))
print("Domains:", df["domain"].nunique())

print("\nDOMAIN-WISE RESULTS")
print(metrics.to_string(index=False))

print("\nOVERALL RESULTS")
print("=" * 60)

print(
    "Mean Precision@5:",
    round(overall_precision, 4)
)

print(
    "Mean Strong Relevance@5:",
    round(overall_strong, 4)
)

print(
    "Mean Reciprocal Rank:",
    round(mean_reciprocal_rank, 4)
)

# -----------------------------------------
# 7. SAVE RESULTS
# -----------------------------------------

metrics.to_csv(OUTPUT, index=False)

summary = {
    "reviewed_records": int(len(df)),
    "domains": int(df["domain"].nunique()),
    "mean_precision_at_5": overall_precision,
    "mean_strong_relevance_at_5": overall_strong,
    "mean_reciprocal_rank": mean_reciprocal_rank,
    "relevance_definition": "labels 1 and 2",
    "strong_relevance_definition": "label 2",
    "evaluation_type": "small human-reviewed diagnostic"
}

with open(SUMMARY, "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=4)

print("\nMetrics saved:", OUTPUT)
print("Summary saved:", SUMMARY)

print("\nSTEP 10.8 COMPLETE")
