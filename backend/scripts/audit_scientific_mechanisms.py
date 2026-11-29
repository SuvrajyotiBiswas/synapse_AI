
from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

DB = ROOT / "data" / "processed" / "synapse_knowledge.db"
OUT = ROOT / "data" / "processed"

if not DB.exists():
    raise FileNotFoundError(DB)

OUT.mkdir(parents=True, exist_ok=True)

print("\nSYNAPSE SCIENTIFIC KNOWLEDGE AUDIT")
print("=" * 65)

conn = sqlite3.connect(DB)

try:
    # Load mechanisms and linked publication records.
    mechanisms = pd.read_sql_query(
        """
        SELECT mechanism_id, name, working_principle,
               source_status, record_origin, data_provenance
        FROM mechanisms
        """,
        conn
    )

    publications = pd.read_sql_query(
        """
        SELECT mechanism_id, paper_id, title,
               doi, paper_url, evidence_status,
               record_origin, data_provenance
        FROM publications
        """,
        conn
    )

finally:
    conn.close()

# Extract base mechanism names.
mechanisms["base_mechanism"] = (
    mechanisms["name"]
    .fillna("")
    .astype(str)
    .str.split(" — ", n=1)
    .str[0]
    .str.strip()
    .str.lower()
)

# Count records per base mechanism.
counts = (
    mechanisms.groupby("base_mechanism")
    .size()
    .rename("mechanism_records")
    .reset_index()
)

# Join publications to mechanisms.
linked = publications.merge(
    mechanisms[["mechanism_id", "base_mechanism"]],
    on="mechanism_id",
    how="left",
    validate="many_to_one"
)

linked["has_doi"] = (
    linked["doi"].fillna("").astype(str).str.strip().ne("")
)

linked["has_url"] = (
    linked["paper_url"].fillna("").astype(str).str.strip().ne("")
)

# Count bibliographic records, not verified evidence.
paper_counts = (
    linked.groupby("base_mechanism")
    .agg(
        linked_publication_rows=("paper_id", "count"),
        rows_with_doi=("has_doi", "sum"),
        rows_with_url=("has_url", "sum"),
        distinct_paper_ids=("paper_id", "nunique")
    )
    .reset_index()
)

report = counts.merge(
    paper_counts,
    on="base_mechanism",
    how="left"
)

for col in [
    "linked_publication_rows",
    "rows_with_doi",
    "rows_with_url",
    "distinct_paper_ids"
]:
    report[col] = report[col].fillna(0).astype(int)

# Publication links are not proof of scientific support.
report["scientific_support_verified"] = False
report["review_status"] = "requires_manual_verification"

report = report.sort_values(
    "base_mechanism"
).reset_index(drop=True)

path = OUT / "scientific_mechanism_audit.csv"
report.to_csv(path, index=False)

print("\nTotal mechanism records:", len(mechanisms))
print("Unique base mechanisms:", len(report))
print("Publication rows:", len(publications))

print("\nMECHANISM AUDIT SUMMARY")
print(
    report[
        [
            "base_mechanism",
            "mechanism_records",
            "linked_publication_rows",
            "rows_with_doi"
        ]
    ].to_string(index=False)
)

print("\nSaved:", path)
print("\nSTEP 10.16.1 COMPLETE")
