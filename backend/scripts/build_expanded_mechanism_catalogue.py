
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

EXISTING = DATA / "mechanism_expansion_queue.csv"
NEW = DATA / "healthcare_evidence_catalogue.csv"
OUTPUT = DATA / "expanded_mechanism_catalogue.csv"

old = pd.read_csv(EXISTING, dtype=str).fillna("")
new = pd.read_csv(NEW, dtype=str).fillna("")

records = []

for _, row in old.iterrows():
    records.append({
        "mechanism_name": row["mechanism_name"],
        "scientific_domain": row.get("scientific_domain", ""),
        "working_principle": row["existing_description"],
        "source": "original_catalogue",
        "evidence_status": "unverified_original"
    })

for _, row in new.iterrows():
    records.append({
        "mechanism_name": row["mechanism_name"],
        "scientific_domain": row["scientific_domain"],
        "working_principle": row["working_principle"],
        "source": "healthcare_expansion",
        "evidence_status": row["catalogue_status"]
    })

df = pd.DataFrame(records)

df["normalized_name"] = (
    df["mechanism_name"].str.strip().str.casefold()
)

df = df.drop_duplicates(
    subset=["normalized_name"]
).drop(columns=["normalized_name"])

df.to_csv(OUTPUT, index=False)

print("\nSYNAPSE EXPANDED MECHANISM CATALOGUE")
print("=" * 55)

print("Original mechanisms:", len(old))
print("Healthcare candidates:", len(new))
print("Total unique mechanisms:", len(df))

print("\nSource distribution:")
print(df["source"].value_counts())

print("\nSaved:", OUTPUT)
print("\nSTEP 10.16.16 COMPLETE")
