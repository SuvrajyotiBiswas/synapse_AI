
from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

DB = ROOT / "data" / "processed" / "synapse_knowledge.db"

METADATA = (
    ROOT / "indexes"
    / "expanded_60_mechanism_metadata.csv"
)

OUTPUT = (
    ROOT / "data" / "processed"
    / "graph_matching_diagnosis.csv"
)

if not DB.exists():
    raise FileNotFoundError(DB)

if not METADATA.exists():
    raise FileNotFoundError(METADATA)

print("\nSYNAPSE KNOWLEDGE GRAPH MATCHING DIAGNOSIS")
print("=" * 55)

metadata = pd.read_csv(
    METADATA, dtype=str
).fillna("")

connection = sqlite3.connect(
    f"file:{DB.as_posix()}?mode=ro",
    uri=True
)

try:
    mechanisms = pd.read_sql_query(
        """
        SELECT mechanism_id, name, record_origin
        FROM mechanisms
        """,
        connection
    )
finally:
    connection.close()

print("\nDATABASE SAMPLE:")
print(mechanisms.head(5).to_string(index=False))

print("\nINDEX SAMPLE:")
print(
    metadata[
        ["mechanism_name", "source"]
    ].head(5).to_string(index=False)
)

def normalize(value):
    return " ".join(str(value).lower().split())

database_names = set(
    mechanisms["name"].dropna().map(normalize)
)

records = []

for _, row in metadata.iterrows():
    name = row["mechanism_name"]

    records.append({
        "mechanism_name": name,
        "source": row["source"],
        "exact_normalized_match": (
            normalize(name) in database_names
        )
    })

report = pd.DataFrame(records)
report.to_csv(OUTPUT, index=False)

print("\nMATCHING SUMMARY")
print("=" * 55)

print("Database records:", len(mechanisms))
print("Index mechanisms:", len(metadata))

print(
    "Matching index mechanisms:",
    int(report["exact_normalized_match"].sum())
)

print(
    "Unmatched index mechanisms:",
    int((~report["exact_normalized_match"]).sum())
)

print("\nUNMATCHED EXAMPLES:")
print(
    report[
        ~report["exact_normalized_match"]
    ].head(15).to_string(index=False)
)

print("\nSaved:", OUTPUT)
print("\nSTEP 10.16.42 COMPLETE")
