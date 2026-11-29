
from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

DB_PATH = (
    ROOT / "data" / "processed" /
    "synapse_knowledge.db"
)

OUTPUT = ROOT / "data" / "processed"

# Fields useful for scientific retrieval
TEXT_FIELDS = {
    "problems": ["title", "problem_description"],
    "concepts": ["concept_name", "definition"],
    "mechanisms": ["name", "working_principle"],
    "analogies": ["shared_principle", "proposed_transfer"],
    "publications": ["title", "abstract"],
    "graph_relationships": ["relationship", "explanation"],
    "innovations": ["solution_title", "description"],
    "materials": ["material_name", "qualitative_properties"],
    "evaluations": ["explanation"],
    "constraints": ["constraint_description"],
    "fusion": ["proposed_innovation", "common_principle"],
    "feedback": ["comment"]
}

if not DB_PATH.exists():
    raise FileNotFoundError(DB_PATH)

conn = sqlite3.connect(DB_PATH)

print("\nSYNAPSE RETRIEVAL CONTENT ANALYSIS")
print("=" * 65)

summary = []

try:
    for table, fields in TEXT_FIELDS.items():

        print(f"\nAnalyzing: {table}")

        columns = {
            row[1]
            for row in conn.execute(
                f'PRAGMA table_info("{table}")'
            )
        }

        valid_fields = [
            field for field in fields
            if field in columns
        ]

        if not valid_fields:
            print("No matching text fields")
            continue

        selected = ", ".join(
            f'"{field}"' for field in valid_fields
        )

        df = pd.read_sql_query(
            f'SELECT {selected} FROM "{table}"',
            conn
        )

        combined = (
            df.fillna("")
            .astype(str)
            .agg(" ".join, axis=1)
            .str.strip()
            .str.replace(r"\s+", " ", regex=True)
        )

        nonempty = combined[combined.ne("")]

        unique_count = nonempty.nunique()

        print("Total records:", len(df))
        print("Nonempty records:", len(nonempty))
        print("Unique text records:", unique_count)

        summary.append({
            "dataset": table,
            "total_records": len(df),
            "nonempty_records": len(nonempty),
            "unique_text_records": unique_count,
            "repeated_text_records":
                len(nonempty) - unique_count,
            "text_fields": ", ".join(valid_fields)
        })

finally:
    conn.close()

report = pd.DataFrame(summary)

path = OUTPUT / "retrieval_content_analysis.csv"
report.to_csv(path, index=False)

print("\n" + "=" * 65)
print("SUMMARY")
print(
    report[
        [
            "dataset",
            "nonempty_records",
            "unique_text_records",
            "repeated_text_records"
        ]
    ].to_string(index=False)
)

print("\nSaved:", path)
print("\nSTEP 10.15.3 COMPLETE")
