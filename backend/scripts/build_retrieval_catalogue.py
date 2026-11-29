
from pathlib import Path
import sqlite3
import re
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "processed" / "synapse_knowledge.db"
OUT = ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

# Start with three scientific retrieval collections.
TABLES = {
    "mechanisms": {
        "id": "mechanism_id",
        "name": "name",
        "description": "working_principle"
    },
    "concepts": {
        "id": "concept_id",
        "name": "concept_name",
        "description": "definition"
    },
    "materials": {
        "id": "material_id",
        "name": "material_name",
        "description": "qualitative_properties"
    }
}

def normalize(text):
    text = str(text or "").strip().lower()

    # Remove synthetic scenario suffixes.
    text = re.split(r"\s+—\s+", text, maxsplit=1)[0]

    text = re.sub(
        r"\s+scenario\s+\d+\b",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(r"\s+", " ", text)
    return text.strip()

conn = sqlite3.connect(DB)

catalogue = []
stats = []

try:
    for table, config in TABLES.items():

        print(f"\nProcessing: {table}")

        query = (
            f'SELECT "{config["id"]}", '
            f'"{config["name"]}", '
            f'"{config["description"]}" '
            f'FROM "{table}"'
        )

        df = pd.read_sql_query(query, conn)

        df["base_name"] = (
            df[config["name"]]
            .fillna("")
            .map(normalize)
        )

        df = df[df["base_name"].ne("")]

        before = len(df)

        unique = df.drop_duplicates(
            subset=["base_name"]
        ).copy()

        for _, row in unique.iterrows():

            catalogue.append({
                "source_table": table,
                "record_id": row[config["id"]],
                "base_name": row["base_name"],
                "description": row[config["description"]],
                "retrieval_text": (
                    row["base_name"] + ". "
                    + str(row[config["description"]] or "")
                )
            })

        stats.append({
            "dataset": table,
            "original_records": before,
            "unique_base_names": len(unique),
            "removed_variations": before - len(unique)
        })

        print("Original:", before)
        print("Unique base names:", len(unique))

finally:
    conn.close()

catalogue_df = pd.DataFrame(catalogue)
stats_df = pd.DataFrame(stats)

catalogue_path = OUT / "scientific_retrieval_catalogue.csv"
stats_path = OUT / "scientific_catalogue_statistics.csv"

catalogue_df.to_csv(catalogue_path, index=False)
stats_df.to_csv(stats_path, index=False)

print("\nCATALOGUE SUMMARY")
print(stats_df.to_string(index=False))

print("\nTotal catalogue entries:", len(catalogue_df))
print("Saved:", catalogue_path)
print("Saved:", stats_path)

print("\nSTEP 10.15.4 COMPLETE")
