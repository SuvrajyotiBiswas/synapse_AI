
from pathlib import Path
import sqlite3
import re
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "processed" / "synapse_knowledge.db"
META = ROOT / "indexes" / "expanded_60_mechanism_metadata.csv"
OUT = ROOT / "data" / "processed" / "mechanism_graph_mapping.csv"

def normalize(text):
    text = str(text).strip().lower()
    text = re.sub(r"\s+", " ", text)
    return text

def base_name(text):
    # Remove the known synthetic scenario suffix.
    text = re.split(r"\s+[–—]\s+", str(text), maxsplit=1)[0]
    return normalize(text)

if not DB.exists() or not META.exists():
    raise FileNotFoundError("Database or metadata file missing")

metadata = pd.read_csv(META, dtype=str).fillna("")

with sqlite3.connect(
    f"file:{DB.as_posix()}?mode=ro", uri=True
) as conn:
    mechanisms = pd.read_sql_query(
        "SELECT mechanism_id, name, record_origin FROM mechanisms",
        conn
    )

mechanisms["base_name"] = mechanisms["name"].map(base_name)

# Group all database IDs belonging to each base mechanism.
groups = mechanisms.groupby("base_name")["mechanism_id"].agg(list)

records = []

for _, row in metadata.iterrows():
    name = row["mechanism_name"]
    key = normalize(name)
    ids = groups.get(key, [])

    records.append({
        "mechanism_name": name,
        "source": row["source"],
        "database_match": bool(ids),
        "matched_record_count": len(ids),
        "representative_mechanism_id": ids[0] if ids else "",
        "matching_method": (
            "normalized_base_name"
            if ids else "unmatched"
        )
    })

report = pd.DataFrame(records)
OUT.parent.mkdir(parents=True, exist_ok=True)
report.to_csv(OUT, index=False)

print("\nSYNAPSE MECHANISM GRAPH MAPPING")
print("=" * 55)

print("Index mechanisms:", len(report))
print("Matched mechanisms:", int(report["database_match"].sum()))
print("Unmatched mechanisms:", int((~report["database_match"]).sum()))

print("\nSOURCE BREAKDOWN")
print(
    report.groupby("source")["database_match"]
    .agg(["count", "sum"]).to_string()
)

print("\nUNMATCHED MECHANISMS")
print(
    report.loc[
        ~report["database_match"],
        ["mechanism_name", "source"]
    ].to_string(index=False)
)

print("\nSaved:", OUT)
print("\nSTEP 10.16.43 COMPLETE")
