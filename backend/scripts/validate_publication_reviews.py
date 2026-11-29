
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SOURCE = DATA / "publication_evidence_review_queue_preliminary.csv"
OUTPUT = DATA / "publication_review_validation.csv"

if not SOURCE.exists():
    raise FileNotFoundError(f"CSV not found: {SOURCE}")

df = pd.read_csv(SOURCE, dtype=str).fillna("")

print("\nSYNAPSE PUBLICATION REVIEW VALIDATION")
print("=" * 50)

required = [
    "paper_id",
    "title",
    "base_mechanism",
    "verified_relevance",
    "evidence_supports_mechanism",
    "review_status"
]

missing = set(required) - set(df.columns)

if missing:
    raise ValueError(f"Missing columns: {missing}")

valid_labels = {"0", "1", "2"}
valid_support = {"yes", "no", "uncertain", ""}
valid_status = {"reviewed", "pending_review"}

issues = []

for _, row in df.iterrows():
    paper_id = row["paper_id"]
    label = row["verified_relevance"].strip()
    support = row["evidence_supports_mechanism"].strip().lower()
    status = row["review_status"].strip().lower()

    if label and label not in valid_labels:
        issues.append((paper_id, "Invalid relevance label"))

    if support not in valid_support:
        issues.append((paper_id, "Invalid evidence support value"))

    if status not in valid_status:
        issues.append((paper_id, "Invalid review status"))

    if status == "reviewed" and not label:
        issues.append((paper_id, "Missing relevance label"))

    if status == "reviewed" and not support:
        issues.append((paper_id, "Missing support decision"))

print("Total records:", len(df))
print("Pending reviews:",
      (df["review_status"].str.lower() == "pending_review").sum())
print("Marked reviewed:",
      (df["review_status"].str.lower() == "reviewed").sum())

print("\nValidation issues:", len(issues))

for paper_id, issue in issues:
    print(f"{paper_id}: {issue}")

df.to_csv(OUTPUT, index=False)

print("\nSaved:", OUTPUT)
print("\nSTEP 10.16.6 COMPLETE")
