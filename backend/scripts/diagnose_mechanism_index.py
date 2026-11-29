
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "indexes"

metadata = pd.read_csv(
    INDEX / "mechanism_metadata.csv",
    low_memory=False
)

embeddings = np.load(
    INDEX / "mechanism_embeddings.npy",
    mmap_mode="r"
)

print("\nSYNAPSE MECHANISM INDEX DIAGNOSTICS")
print("=" * 55)

print("Total records:", len(metadata))
print("Embedding shape:", embeddings.shape)

# -----------------------------------------
# 1. CHECK MECHANISM DIVERSITY
# -----------------------------------------

metadata["base_mechanism"] = (
    metadata["name"]
    .fillna("")
    .astype(str)
    .str.split(" — ", n=1)
    .str[0]
    .str.strip()
    .str.lower()
)

print("\nUnique base mechanisms:",
      metadata["base_mechanism"].nunique())

print("\nTop repeated mechanisms:")
print(
    metadata["base_mechanism"]
    .value_counts()
    .head(15)
)

# -----------------------------------------
# 2. CHECK DUPLICATE TEXT
# -----------------------------------------

if "combined_text" in metadata.columns:
    text_column = "combined_text"
else:
    text_column = "working_principle"

duplicate_count = metadata[text_column].duplicated().sum()

print("\nDuplicate text records:", duplicate_count)

# -----------------------------------------
# 3. CHECK DATA ORIGIN
# -----------------------------------------

for column in [
    "record_origin",
    "data_provenance",
    "source_status"
]:
    if column in metadata.columns:
        print(f"\n{column} distribution:")
        print(
            metadata[column]
            .fillna("Missing")
            .value_counts()
            .head(10)
        )

# -----------------------------------------
# 4. CHECK EMBEDDING QUALITY
# -----------------------------------------

norms = np.linalg.norm(
    np.asarray(embeddings[:1000]),
    axis=1
)

print("\nEmbedding norm statistics:")
print("Minimum:", round(float(norms.min()), 4))
print("Maximum:", round(float(norms.max()), 4))
print("Average:", round(float(norms.mean()), 4))

# -----------------------------------------
# 5. SAVE SUMMARY
# -----------------------------------------

summary = (
    metadata["base_mechanism"]
    .value_counts()
    .rename_axis("base_mechanism")
    .reset_index(name="record_count")
)

output = INDEX / "mechanism_diversity_report.csv"
summary.to_csv(output, index=False)

print("\nReport saved:", output)
print("\nSTEP 10.3 COMPLETE")
