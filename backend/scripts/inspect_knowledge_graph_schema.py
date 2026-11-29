
from pathlib import Path
import sqlite3
import json

ROOT = Path(__file__).resolve().parents[1]

DB = (
    ROOT / "data" / "processed"
    / "synapse_knowledge.db"
)

OUTPUT = (
    ROOT / "data" / "processed"
    / "knowledge_graph_schema_inspection.json"
)

if not DB.exists():
    raise FileNotFoundError(f"Database not found: {DB}")

print("\nSYNAPSE KNOWLEDGE GRAPH DATABASE INSPECTION")
print("=" * 60)

report = {}

# Read-only connection protects the existing database.
connection = sqlite3.connect(
    f"file:{DB.as_posix()}?mode=ro",
    uri=True
)

try:
    tables = connection.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name
    """).fetchall()

    print("\nTotal tables:", len(tables))

    for (table_name,) in tables:
        if not table_name.replace("_", "").isalnum():
            continue

        columns = connection.execute(
            f'PRAGMA table_info("{table_name}")'
        ).fetchall()

        foreign_keys = connection.execute(
            f'PRAGMA foreign_key_list("{table_name}")'
        ).fetchall()

        count = connection.execute(
            f'SELECT COUNT(*) FROM "{table_name}"'
        ).fetchone()[0]

        column_names = [col[1] for col in columns]

        report[table_name] = {
            "row_count": count,
            "columns": column_names,
            "foreign_keys": [
                {
                    "references_table": fk[2],
                    "from_column": fk[3],
                    "to_column": fk[4]
                }
                for fk in foreign_keys
            ]
        }

        print(f"\nTABLE: {table_name}")
        print("Rows:", count)
        print("Columns:", ", ".join(column_names))

        if foreign_keys:
            print("Declared foreign keys:")
            for fk in foreign_keys:
                print(
                    f"  {fk[3]} -> {fk[2]}.{fk[4]}"
                )
        else:
            print("Declared foreign keys: none")

finally:
    connection.close()

with open(OUTPUT, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print("\nSaved:", OUTPUT)
print("\nSTEP 10.16.40 COMPLETE")
