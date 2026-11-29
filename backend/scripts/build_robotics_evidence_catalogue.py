
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SOURCE = DATA / "robotics_scientific_review_preliminary.csv"

CATALOGUE = DATA / "robotics_evidence_catalogue.csv"
PENDING = DATA / "robotics_pending_verification.csv"

if not SOURCE.exists():
    raise FileNotFoundError(f"Missing file: {SOURCE}")

df = pd.read_csv(SOURCE, dtype=str).fillna("")

required = {
    "mechanism_name",
    "scientific_domain",
    "working_principle",
    "scientific_review_status",
    "mechanism_supported",
    "research_doi"
}

missing = required - set(df.columns)

if missing:
    raise ValueError(f"Missing columns: {sorted(missing)}")

if df["mechanism_name"].str.strip().str.casefold().duplicated().any():
    raise ValueError("Duplicate mechanism names found")

df["catalogue_status"] = "pending_evidence_verification"

# A DOI and review decision are screening conditions,
# not proof that the publication supports the mechanism.
screened = (
    df["scientific_review_status"]
      .str.strip().str.lower().eq("reviewed")
    & df["mechanism_supported"]
      .str.strip().str.lower().eq("yes")
    & df["research_doi"].str.strip().ne("")
)

df.loc[screened, "catalogue_status"] = "reviewed_with_doi"

df.to_csv(CATALOGUE, index=False)

pending = df[
    df["catalogue_status"] == "pending_evidence_verification"
].copy()

pending.to_csv(PENDING, index=False)

print("\nSYNAPSE ROBOTICS EVIDENCE CATALOGUE")
print("=" * 55)

print("Total robotics candidates:", len(df))
print("Reviewed with DOI:", int(screened.sum()))
print("Pending evidence verification:", len(pending))

print("\nSaved:", CATALOGUE)
print("Saved:", PENDING)

print("\nSTEP 10.16.27 COMPLETE")
