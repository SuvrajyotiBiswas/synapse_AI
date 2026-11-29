
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SOURCE = DATA / "expanded_retrieval_evaluation.csv"
OUTPUT = DATA / "expanded_retrieval_gaps.csv"

df = pd.read_csv(SOURCE)

expanded = df[
    df["index_version"] == "expanded"
].copy()

expanded["priority"] = expanded["precision_at_5"].apply(
    lambda x: "High" if x < 0.6
    else "Medium" if x < 0.8
    else "Low"
)

expanded["strong_relevance_gap"] = (
    1 - expanded["strong_relevance_at_5"]
)

expanded = expanded.sort_values(
    ["precision_at_5", "strong_relevance_at_5"]
)

expanded.to_csv(OUTPUT, index=False)

print("\nSYNAPSE RETRIEVAL GAP ANALYSIS")
print("=" * 55)

print(expanded.to_string(index=False))

print("\nHigh-priority domains:")
high = expanded[expanded["priority"] == "High"]

for domain in high["domain"]:
    print("-", domain)

print("\nSaved:", OUTPUT)
print("\nSTEP 10.16.22 COMPLETE")
