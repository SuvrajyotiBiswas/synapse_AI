
from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "processed" / "synapse_knowledge.db"
OUT = ROOT / "data" / "processed"

OUT.mkdir(parents=True, exist_ok=True)

print("\nSYNAPSE PUBLICATION EVIDENCE AUDIT")
print("=" * 65)

conn = sqlite3.connect(DB)

try:
    papers = pd.read_sql_query(
        """
        SELECT paper_id, mechanism_id, title, doi,
               paper_url, verification_url,
               evidence_status, record_origin,
               data_provenance
        FROM publications
        """,
        conn
    )
finally:
    conn.close()

def present(series):
    return series.fillna("").astype(str).str.strip().ne("")

papers["has_doi"] = present(papers["doi"])
papers["has_url"] = present(papers["paper_url"])
papers["has_verification_url"] = present(
    papers["verification_url"]
)

papers["normalized_title"] = (
    papers["title"]
    .fillna("")
    .astype(str)
    .str.lower()
    .str.strip()
    .str.replace(r"\s+", " ", regex=True)
)

valid_titles = papers.loc[
    papers["normalized_title"].ne(""),
    "normalized_title"
]

print("\nTotal publication rows:", len(papers))
print("Unique nonempty titles:", valid_titles.nunique())
print("Rows with DOI:", int(papers["has_doi"].sum()))
print("Rows with paper URL:", int(papers["has_url"].sum()))
print(
    "Rows with verification URL:",
    int(papers["has_verification_url"].sum())
)

print("\nEVIDENCE STATUS COUNTS")
print(
    papers["evidence_status"]
    .fillna("MISSING")
    .value_counts()
    .to_string()
)

print("\nRECORD ORIGIN COUNTS")
print(
    papers["record_origin"]
    .fillna("MISSING")
    .value_counts()
    .to_string()
)

print("\nMOST REPEATED TITLES")

repeated = (
    valid_titles
    .value_counts()
    .head(15)
)

print(repeated.to_string())

summary = pd.DataFrame([{
    "total_rows": len(papers),
    "unique_titles": valid_titles.nunique(),
    "rows_with_doi": int(papers["has_doi"].sum()),
    "rows_with_url": int(papers["has_url"].sum()),
    "rows_with_verification_url": int(
        papers["has_verification_url"].sum()
    )
}])

summary_path = OUT / "publication_evidence_audit.csv"
titles_path = OUT / "publication_title_frequency.csv"

summary.to_csv(summary_path, index=False)

(
    valid_titles.value_counts()
    .rename_axis("publication_title")
    .reset_index(name="frequency")
    .to_csv(titles_path, index=False)
)

print("\nSaved:", summary_path)
print("Saved:", titles_path)
print("\nSTEP 10.16.2 COMPLETE")
