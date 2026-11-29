
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SOURCE = DATA / "scientific_retrieval_catalogue.csv"
OUTPUT = DATA / "mechanism_expansion_queue.csv"

if not SOURCE.exists():
    raise FileNotFoundError(f"Missing catalogue: {SOURCE}")

df = pd.read_csv(SOURCE, dtype=str).fillna("")

print("\nSYNAPSE MECHANISM EXPANSION")
print("=" * 50)

print("Available columns:", list(df.columns))
print("\nSource table values:")
print(df["source_table"].value_counts())

required = {"source_table", "base_name", "description"}
missing = required - set(df.columns)

if missing:
    raise ValueError(f"Missing columns: {missing}")

# Select only mechanism records
mechanisms = df[
    df["source_table"].str.strip().str.lower()
    .isin(["mechanisms", "03_natural_mechanisms"])
].copy()

# Remove repeated mechanisms
mechanisms = mechanisms.drop_duplicates(
    subset=["base_name"]
).reset_index(drop=True)

queue = pd.DataFrame({
    "mechanism_name": mechanisms["base_name"],
    "existing_description": mechanisms["description"],
    "scientific_domain": "",
    "improved_working_principle": "",
    "research_title": "",
    "research_doi": "",
    "evidence_status": "needs_verification",
    "review_status": "pending_review"
})

queue.to_csv(OUTPUT, index=False)

print("\nExisting unique mechanisms:", len(queue))
print("Expansion queue saved:", OUTPUT)

print("\nSTEP 10.16.9 COMPLETE")
