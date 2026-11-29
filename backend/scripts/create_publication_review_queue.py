
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SOURCE = DATA / "verified_publication_catalogue.csv"
OUTPUT = DATA / "publication_evidence_review_queue.csv"

if not SOURCE.exists():
    raise FileNotFoundError(SOURCE)

df = pd.read_csv(SOURCE, dtype=str).fillna("")

# Initial title-based assessments only.
# These are NOT verified scientific conclusions.
initial_assessments = {
    "R000001": "plausible",
    "R000002": "plausible",
    "R000003": "plausible",
    "R000004": "indirect",
    "R000005": "likely_mismatch",
    "R000006": "likely_mismatch",
    "R000007": "likely_mismatch",
    "R000008": "likely_mismatch",
    "R000009": "likely_mismatch"
}

df["initial_assessment"] = (
    df["paper_id"]
    .map(initial_assessments)
    .fillna("unassessed")
)

# Human-review fields
df["verified_relevance"] = ""
df["evidence_supports_mechanism"] = ""
df["review_notes"] = ""
df["review_status"] = "pending_review"

columns = [
    "paper_id",
    "title",
    "base_mechanism",
    "doi",
    "paper_url",
    "initial_assessment",
    "verified_relevance",
    "evidence_supports_mechanism",
    "review_notes",
    "review_status"
]

df[columns].to_csv(OUTPUT, index=False)

print("\nSYNAPSE PUBLICATION EVIDENCE REVIEW")
print("=" * 60)

print("\nRecords requiring review:", len(df))

print(
    df[
        [
            "paper_id",
            "base_mechanism",
            "initial_assessment"
        ]
    ].to_string(index=False)
)

print("\nSaved:", OUTPUT)
print("\nSTEP 10.16.4 COMPLETE")
