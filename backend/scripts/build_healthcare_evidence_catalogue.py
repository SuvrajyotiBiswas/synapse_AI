
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SOURCE = DATA / "healthcare_scientific_review_preliminary.csv"

CATALOGUE = DATA / "healthcare_evidence_catalogue.csv"
PENDING = DATA / "healthcare_pending_verification.csv"

if not SOURCE.exists():
    raise FileNotFoundError(f"Missing file: {SOURCE}")

df = pd.read_csv(SOURCE, dtype=str).fillna("")

required = {
    "mechanism_name",
    "working_principle",
    "scientific_review_status",
    "research_doi"
}

missing = required - set(df.columns)

if missing:
    raise ValueError(f"Missing columns: {sorted(missing)}")

if df["mechanism_name"].str.strip().duplicated().any():
    raise ValueError("Duplicate mechanism names found")

# All entries remain provisional until evidence review.
df["catalogue_status"] = "pending_evidence_verification"

# Only accept explicitly reviewed entries with a DOI
# and a positive scientific support decision.
approved = (
    df["scientific_review_status"]
        .str.strip().str.lower().eq("reviewed")
    & df["mechanism_supported"]
        .str.strip().str.lower().eq("yes")
    & df["research_doi"].str.strip().ne("")
)

df.loc[approved, "catalogue_status"] = "reviewed_with_doi"

df.to_csv(CATALOGUE, index=False)

pending = df[
    df["catalogue_status"] == "pending_evidence_verification"
].copy()

pending.to_csv(PENDING, index=False)

print("\nSYNAPSE HEALTHCARE EVIDENCE CATALOGUE")
print("=" * 55)

print("Total candidates:", len(df))
print("Reviewed with DOI:", approved.sum())
print("Pending verification:", len(pending))

print("\nSaved:", CATALOGUE)
print("Saved:", PENDING)

print("\nSTEP 10.16.15 COMPLETE")
