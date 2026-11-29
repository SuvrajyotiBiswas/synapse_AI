
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SOURCE = DATA / "robotics_mechanism_validation.csv"
OUTPUT = DATA / "robotics_scientific_review_queue.csv"

if not SOURCE.exists():
    raise FileNotFoundError(f"Missing file: {SOURCE}")

df = pd.read_csv(SOURCE, dtype=str).fillna("")

required = {
    "mechanism_name",
    "scientific_domain",
    "working_principle",
    "validation_status"
}

missing = required - set(df.columns)
if missing:
    raise ValueError(f"Missing columns: {sorted(missing)}")

# Select structurally valid candidates only
df = df[
    df["validation_status"].str.strip()
    == "Needs scientific review"
].copy()

if df.empty:
    raise ValueError("No valid candidates found")

# Prepare fields for scientific review
df["definition_accurate"] = ""
df["mechanism_supported"] = ""
df["relevance_to_fewer_joints"] = ""
df["research_title"] = ""
df["research_doi"] = ""
df["scientific_review_notes"] = ""
df["scientific_review_status"] = "pending_review"

df.to_csv(OUTPUT, index=False)

print("\nSYNAPSE ROBOTICS SCIENTIFIC REVIEW")
print("=" * 55)

print("Candidates prepared:", len(df))
print(
    "Pending scientific reviews:",
    (df["scientific_review_status"] == "pending_review").sum()
)

print("\nMECHANISMS")
for name in df["mechanism_name"]:
    print("-", name)

print("\nSaved:", OUTPUT)
print("\nSTEP 10.16.25 COMPLETE")
