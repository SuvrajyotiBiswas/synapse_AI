
from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "processed" / "synapse_knowledge.db"
OUT = ROOT / "data" / "processed"

OUT.mkdir(parents=True, exist_ok=True)

print("\nSYNAPSE PUBLICATION CATALOGUE")
print("=" * 60)

if not DB.exists():
    raise FileNotFoundError(DB)

conn = sqlite3.connect(DB)

try:
    papers = pd.read_sql_query(
        """
        SELECT
            paper_id,
            mechanism_id,
            title,
            authors,
            publication_year,
            journal,
            doi,
            paper_url,
            verification_url,
            abstract,
            evidence_status,
            record_origin,
            data_provenance
        FROM publications
        WHERE record_origin = ?
          AND evidence_status = ?
        """,
        conn,
        params=(
            "verified_publication_metadata",
            "bibliography_verified_abstract_not_imported"
        )
    )

    mechanisms = pd.read_sql_query(
        """
        SELECT mechanism_id, name
        FROM mechanisms
        """,
        conn
    )

finally:
    conn.close()

catalogue = papers.merge(
    mechanisms,
    on="mechanism_id",
    how="left",
    validate="many_to_one"
)

catalogue["base_mechanism"] = (
    catalogue["name"]
    .fillna("")
    .astype(str)
    .str.split(" — ", n=1)
    .str[0]
    .str.strip()
)

# These records have verified bibliographic metadata,
# but scientific support is NOT yet verified.
catalogue["scientific_support_verified"] = False
catalogue["review_status"] = "needs_evidence_review"

columns = [
    "paper_id",
    "title",
    "authors",
    "publication_year",
    "journal",
    "doi",
    "paper_url",
    "verification_url",
    "abstract",
    "mechanism_id",
    "base_mechanism",
    "evidence_status",
    "record_origin",
    "data_provenance",
    "scientific_support_verified",
    "review_status"
]

catalogue = catalogue[columns]

path = OUT / "verified_publication_catalogue.csv"
catalogue.to_csv(path, index=False)

print("\nBibliographic records:", len(catalogue))

print("\nPUBLICATIONS AND LINKED MECHANISMS")
print(
    catalogue[
        [
            "paper_id",
            "title",
            "base_mechanism",
            "review_status"
        ]
    ].to_string(index=False)
)

print("\nSaved:", path)
print("\nSTEP 10.16.3 COMPLETE")
