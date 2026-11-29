
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SOURCE = DATA / "healthcare_mechanism_validation.csv"
OUTPUT = DATA / "healthcare_scientific_review_queue.csv"

if not SOURCE.exists():
    raise FileNotFoundError(f"File not found: {SOURCE}")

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

# Only structurally valid candidates
df = df[
    df["validation_status"] == "Needs scientific review"
].copy()

# Review fields are intentionally blank.
# Scientific verification must be evidence-based.
df["definition_accurate"] = ""
df["mechanism_supported"] = ""
df["relevance_to_exercise_cramps"] = ""
df["research_title"] = ""
df["research_doi"] = ""
df["scientific_review_notes"] = ""
df["scientific_review_status"] = "pending_review"

df.to_csv(OUTPUT, index=False)

print("\nSYNAPSE HEALTHCARE SCIENTIFIC REVIEW")
print("=" * 55)

print("Candidates prepared:", len(df))
print("Pending scientific reviews:",
      (df["scientific_review_status"] == "pending_review").sum())

print("\nMECHANISMS")
for name in df["mechanism_name"]:
    print("-", name)

print("\nSaved:", OUTPUT)
print("\nSTEP 10.16.13 COMPLETE")
