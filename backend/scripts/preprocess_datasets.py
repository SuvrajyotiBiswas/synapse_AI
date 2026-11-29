
from pathlib import Path
import pandas as pd
import re

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw"
PROCESSED = BASE / "data" / "processed"

PROCESSED.mkdir(parents=True, exist_ok=True)

# Actual text columns from the SYNAPSE dataset pack
TEXT_FIELDS = {
    "01": ["title", "problem_description", "keywords",
           "root_causes", "desired_outcome"],
    "02": ["concept_name", "definition", "keywords"],
    "03": ["name", "working_principle", "keywords",
           "limitations"],
    "04": ["mechanism_name", "shared_principle",
           "proposed_transfer", "limitations"],
    "05": ["title", "abstract", "ai_interpretation"],
    "06": ["relationship", "explanation"],
    "07": ["solution_title", "description",
           "working_principle", "advantages", "risks"],
    "08": ["material_name", "qualitative_properties",
           "typical_applications"],
    "09": ["explanation"],
    "10": ["constraint_type", "constraint_description"],
    "11": ["proposed_innovation", "common_principle",
           "implementation_options"],
    "12": ["comment", "event_type"],
}

def clean_text(value):
    value = str(value)
    value = re.sub(r"\s+", " ", value)
    return value.strip()

files = sorted(RAW.glob("*.csv"))

if len(files) != 12:
    raise RuntimeError(
        f"Expected 12 CSV files, found {len(files)}"
    )

total = 0

for file in files:
    prefix = file.name[:2]

    print(f"\nProcessing: {file.name}")

    df = pd.read_csv(
        file,
        dtype=str,
        keep_default_na=False
    )

    # Preserve every original row and identifier.
    # Clean whitespace without changing the raw files.
    for col in df.columns:
        df[col] = df[col].map(clean_text)

    fields = [
        col for col in TEXT_FIELDS.get(prefix, [])
        if col in df.columns
    ]

    if not fields:
        print("WARNING: No matching text fields found")

    # Join selected fields into one searchable text column.
    df["combined_text"] = df[fields].apply(
        lambda row: " ".join(
            value for value in row if value
        ),
        axis=1
    ) if fields else ""

    df["text_length"] = df["combined_text"].str.len()

    # Do not remove records with empty text:
    # they may still be useful as graph or metadata records.
    empty_text = (df["text_length"] == 0).sum()

    # Preserve the existing provenance information.
    if "data_provenance" not in df.columns:
        df["data_provenance"] = "unknown"

    output = PROCESSED / file.name

    df.to_csv(
        output,
        index=False,
        encoding="utf-8"
    )

    total += len(df)

    print("Rows:", f"{len(df):,}")
    print("Text fields:", fields)
    print("Empty combined text:", empty_text)
    print("Saved:", output)

print("\n" + "=" * 55)
print("PREPROCESSING COMPLETE")
print("Datasets:", len(files))
print("Total records:", f"{total:,}")
print("=" * 55)
