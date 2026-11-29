
from pathlib import Path
import pandas as pd
import json

ROOT = Path(__file__).resolve().parents[1]

RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "data" / "processed"

OUTPUT.mkdir(parents=True, exist_ok=True)

files = sorted(RAW.glob("*.csv"))

print("\nSYNAPSE DATASET AUDIT")
print("=" * 65)

if not files:
    raise FileNotFoundError(
        f"No CSV files found in {RAW}"
    )

summary = []
details = {}
total_records = 0

for file in files:

    print(f"\nAnalyzing: {file.name}")

    df = pd.read_csv(file, low_memory=False)

    rows, columns = df.shape
    total_records += rows

    missing = int(df.isna().sum().sum())
    duplicates = int(df.duplicated().sum())

    summary.append({
        "dataset": file.name,
        "records": rows,
        "columns": columns,
        "missing_cells": missing,
        "duplicate_rows": duplicates
    })

    details[file.name] = {
        "records": rows,
        "columns": df.columns.tolist(),
        "data_types": {
            col: str(dtype)
            for col, dtype in df.dtypes.items()
        },
        "missing_by_column": {
            col: int(count)
            for col, count in df.isna().sum().items()
        },
        "duplicate_rows": duplicates
    }

    print("Records:", rows)
    print("Columns:", columns)
    print("Missing cells:", missing)
    print("Duplicate rows:", duplicates)

    print("Column names:")
    for column in df.columns:
        print(" -", column)

summary_df = pd.DataFrame(summary)

summary_path = OUTPUT / "all_datasets_audit.csv"
details_path = OUTPUT / "all_datasets_schema.json"

summary_df.to_csv(summary_path, index=False)

with open(details_path, "w", encoding="utf-8") as f:
    json.dump(details, f, indent=4)

print("\n" + "=" * 65)
print("TOTAL DATASETS:", len(files))
print("TOTAL RECORDS:", total_records)

print("\nAudit saved:")
print(summary_path)
print(details_path)

print("\nSTEP 10.14.1 COMPLETE")
