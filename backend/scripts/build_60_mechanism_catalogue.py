
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

EXISTING = DATA / "expanded_mechanism_catalogue.csv"
ROBOTICS = DATA / "robotics_evidence_catalogue.csv"
OUTPUT = DATA / "expanded_60_mechanism_catalogue.csv"

for path in [EXISTING, ROBOTICS]:
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

old = pd.read_csv(EXISTING, dtype=str).fillna("")
new = pd.read_csv(ROBOTICS, dtype=str).fillna("")

required_old = {
    "mechanism_name", "scientific_domain",
    "working_principle", "source", "evidence_status"
}
required_new = {
    "mechanism_name", "scientific_domain",
    "working_principle", "catalogue_status"
}

if required_old - set(old.columns):
    raise ValueError("Missing columns in existing catalogue")

if required_new - set(new.columns):
    raise ValueError("Missing columns in robotics catalogue")

old = old[list(required_old)].copy()

robotics = pd.DataFrame({
    "mechanism_name": new["mechanism_name"],
    "scientific_domain": new["scientific_domain"],
    "working_principle": new["working_principle"],
    "source": "robotics_expansion",
    "evidence_status": new["catalogue_status"]
})

combined = pd.concat([old, robotics], ignore_index=True)

combined["normalized_name"] = (
    combined["mechanism_name"]
    .str.strip()
    .str.casefold()
)

duplicates = combined["normalized_name"].duplicated()

if duplicates.any():
    print("Duplicate names removed:")
    print(combined.loc[duplicates, "mechanism_name"].tolist())

combined = combined.drop_duplicates(
    subset=["normalized_name"]
).drop(columns=["normalized_name"])

combined.to_csv(OUTPUT, index=False)

print("\nSYNAPSE 60-MECHANISM CATALOGUE")
print("=" * 55)

print("Existing mechanisms:", len(old))
print("Robotics candidates:", len(robotics))
print("Total unique mechanisms:", len(combined))

print("\nSource distribution:")
print(combined["source"].value_counts())

print("\nSaved:", OUTPUT)
print("\nSTEP 10.16.28 COMPLETE")
