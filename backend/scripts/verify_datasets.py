
from pathlib import Path
import pandas as pd

# Locate the original backend folder
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"

print("=" * 60)
print("SYNAPSE DATASET VERIFICATION")
print("=" * 60)

files = sorted(DATA_DIR.glob("*.csv"))

if len(files) != 12:
    raise RuntimeError(
        f"Expected 12 CSV files, found {len(files)} "
        f"in {DATA_DIR}"
    )

total_records = 0

for file in files:
    df = pd.read_csv(
        file,
        dtype=str,
        keep_default_na=False
    )

    rows, columns = df.shape
    total_records += rows

    print(f"\nDataset: {file.name}")
    print(f"Records: {rows:,}")
    print(f"Columns: {columns}")

    # Detect duplicate record identifiers
    id_column = df.columns[0]
    duplicates = df[id_column].duplicated().sum()

    print(f"Duplicate IDs: {duplicates}")

    # Check provenance labels
    if "data_provenance" in df.columns:
        print("Provenance:")
        print(df["data_provenance"].value_counts().to_dict())
    else:
        print("WARNING: Missing data_provenance column")

    if rows < 50000:
        print("WARNING: Dataset has fewer than 50,000 records")

print("\n" + "=" * 60)
print(f"TOTAL DATASETS: {len(files)}")
print(f"TOTAL RECORDS: {total_records:,}")
print("=" * 60)
