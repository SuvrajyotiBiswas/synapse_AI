
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

df = pd.read_csv(DATA / "test_pairs.csv")

fields = [
    "shared_principle",
    "proposed_transfer",
    "data_provenance"
]

missing = df[fields].isna().any(axis=1)

review = df.loc[missing].copy()

review["quality_review_status"] = "pending"
review["verified_label"] = pd.NA
review["quality_review_notes"] = ""

output = DATA / "quality_review_queue.csv"
review.to_csv(output, index=False)

print("SYNAPSE QUALITY REVIEW")
print("=" * 40)
print("Total test records:", len(df))
print("Records requiring review:", len(review))
print("Review file saved:", output)
