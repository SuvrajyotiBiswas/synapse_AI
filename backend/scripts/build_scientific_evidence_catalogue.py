
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SOURCE = DATA / "publication_evidence_review_queue_preliminary.csv"

PROVISIONAL = DATA / "provisional_scientific_evidence.csv"
PENDING = DATA / "publication_evidence_pending.csv"
VERIFIED = DATA / "verified_scientific_evidence.csv"

if not SOURCE.exists():
    raise FileNotFoundError(f"Missing file: {SOURCE}")

df = pd.read_csv(SOURCE, dtype=str).fillna("")

required = {
    "paper_id", "title", "base_mechanism",
    "doi", "verified_relevance",
    "evidence_supports_mechanism", "review_status"
}

missing = required - set(df.columns)
if missing:
    raise ValueError(f"Missing columns: {sorted(missing)}")

if df["paper_id"].duplicated().any():
    raise ValueError("Duplicate paper IDs found")

# Previously identified as supported by source inspection.
# Still awaiting formal review approval.
supported_ids = {"R000001", "R000002"}

df["evidence_status"] = "pending_verification"

df.loc[
    df["paper_id"].isin(supported_ids),
    "evidence_status"
] = "source_supported_pending_approval"

# A publication can enter the final verified catalogue
# only after explicit review approval.
approved = (
    df["review_status"].str.strip().str.lower().eq("reviewed")
    & df["verified_relevance"].str.strip().eq("2")
    & df["evidence_supports_mechanism"]
        .str.strip().str.lower().eq("yes")
    & df["paper_id"].isin(supported_ids)
)

df.loc[approved, "evidence_status"] = "verified"

provisional = df[
    df["evidence_status"] == "source_supported_pending_approval"
].copy()

pending = df[
    df["evidence_status"] == "pending_verification"
].copy()

verified = df[
    df["evidence_status"] == "verified"
].copy()

provisional.to_csv(PROVISIONAL, index=False)
pending.to_csv(PENDING, index=False)
verified.to_csv(VERIFIED, index=False)

print("\nSYNAPSE SCIENTIFIC EVIDENCE CATALOGUE")
print("=" * 55)

print("Total publication relationships:", len(df))
print("Provisional source-supported:", len(provisional))
print("Pending further verification:", len(pending))
print("Approved verified relationships:", len(verified))

print("\nPROVISIONAL EVIDENCE")
for _, row in provisional.iterrows():
    print(f"{row['paper_id']} | {row['base_mechanism']}")

print("\nFILES SAVED")
print(PROVISIONAL)
print(PENDING)
print(VERIFIED)

print("\nSTEP 10.16.8 COMPLETE")
