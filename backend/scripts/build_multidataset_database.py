
from pathlib import Path
import sqlite3
import pandas as pd
import re

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DB_DIR = ROOT / "data" / "processed"
DB_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DB_DIR / "synapse_knowledge.db"

FILES = {
    "problems": "01_problem_statements.csv",
    "concepts": "02_scientific_concepts.csv",
    "mechanisms": "03_natural_mechanisms.csv",
    "analogies": "04_cross_domain_analogies.csv",
    "publications": "05_research_publications.csv",
    "graph_relationships": "06_knowledge_graph_relationships.csv",
    "innovations": "07_innovations_and_patents.csv",
    "materials": "08_engineering_materials.csv",
    "evaluations": "09_solution_evaluations.csv",
    "constraints": "10_constraints_and_requirements.csv",
    "fusion": "11_idea_fusion_examples.csv",
    "feedback": "12_user_feedback_and_history.csv"
}

INDEX_COLUMNS = {
    "problems": ["problem_id", "discipline_id"],
    "concepts": ["concept_id", "mechanism_id"],
    "mechanisms": ["mechanism_id", "discipline_id"],
    "analogies": ["analogy_id", "problem_id", "mechanism_id"],
    "publications": ["paper_id", "mechanism_id"],
    "graph_relationships": ["source_id", "target_id"],
    "innovations": ["solution_id", "problem_id", "analogy_id"],
    "materials": ["material_id"],
    "evaluations": ["solution_id", "problem_id"],
    "constraints": ["problem_id"],
    "fusion": [
        "problem_id", "mechanism_id_1",
        "mechanism_id_2", "concept_id_1",
        "concept_id_2"
    ],
    "feedback": ["solution_id"]
}

def safe_name(value):
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", value):
        raise ValueError(f"Invalid SQL identifier: {value}")
    return value

print("\nSYNAPSE MULTI-DATASET DATABASE")
print("=" * 60)

# Build into a temporary database first.
TEMP_PATH = DB_DIR / "synapse_knowledge_building.db"

if TEMP_PATH.exists():
    TEMP_PATH.unlink()

connection = sqlite3.connect(TEMP_PATH)

try:
    total = 0

    for table, filename in FILES.items():
        print(f"\nImporting {filename}")

        path = RAW / filename

        if not path.exists():
            raise FileNotFoundError(path)

        imported = 0

        for chunk in pd.read_csv(
            path,
            dtype=str,
            chunksize=5000,
            low_memory=False
        ):
            chunk.to_sql(
                table,
                connection,
                if_exists="append",
                index=False
            )
            imported += len(chunk)

        total += imported
        print(f"Imported: {imported:,} records")

        columns = {
            row[1]
            for row in connection.execute(
                f'PRAGMA table_info("{safe_name(table)}")'
            )
        }

        for column in INDEX_COLUMNS.get(table, []):
            if column not in columns:
                continue

            index_name = safe_name(
                f"idx_{table}_{column}"
            )

            connection.execute(
                f'CREATE INDEX IF NOT EXISTS "{index_name}" '
                f'ON "{safe_name(table)}" '
                f'("{safe_name(column)}")'
            )

    connection.commit()

    print("\n" + "=" * 60)
    print("VERIFYING DATABASE")

    verified_total = 0

    for table in FILES:
        count = connection.execute(
            f'SELECT COUNT(*) FROM "{safe_name(table)}"'
        ).fetchone()[0]

        verified_total += count
        print(f"{table}: {count:,}")

    if verified_total != total:
        raise ValueError("Database record count mismatch")

    check = connection.execute(
        "PRAGMA integrity_check"
    ).fetchone()[0]

    if check != "ok":
        raise RuntimeError(f"SQLite integrity check failed: {check}")

    connection.close()

    # Replace only after successful verification.
    TEMP_PATH.replace(DB_PATH)

    print("\nTOTAL RECORDS:", verified_total)
    print("DATABASE:", DB_PATH)
    print("\nSTEP 10.15.1 COMPLETE")

except Exception:
    connection.close()
    raise
