
from pathlib import Path
import json
import re

import numpy as np
import pandas as pd
import torch

from sentence_transformers import SentenceTransformer

# -----------------------------------------
# 1. CONFIGURATION
# -----------------------------------------

ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "data" / "processed"
MODELS = ROOT / "models"
INDEX = ROOT / "indexes"

SOURCE = DATA / "03_natural_mechanisms.csv"

OUTPUT_EMBEDDINGS = (
    INDEX / "mechanism_embeddings_clean.npy"
)

OUTPUT_METADATA = (
    INDEX / "mechanism_metadata_clean.csv"
)

OUTPUT_INFO = (
    INDEX / "mechanism_index_clean_info.json"
)

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

BATCH_SIZE = 32

print("Device:", DEVICE)

# -----------------------------------------
# 2. LOAD DATASET
# -----------------------------------------

df = pd.read_csv(SOURCE, low_memory=False)

required = [
    "mechanism_id",
    "name",
    "working_principle"
]

missing = set(required) - set(df.columns)

if missing:
    raise ValueError(f"Missing columns: {missing}")

df = (
    df.dropna(subset=required)
    .drop_duplicates(subset=["mechanism_id"])
    .reset_index(drop=True)
)

print("Mechanisms loaded:", len(df))

# -----------------------------------------
# 3. CLEAN SCIENTIFIC TEXT
# -----------------------------------------

def extract_base_name(name):
    return str(name).split(" — ", 1)[0].strip()


def clean_principle(text):
    text = str(text).strip()

    # Remove synthetic adaptation prefix
    text = re.sub(
        r"^Illustrative adaptation of\s*",
        "",
        text,
        flags=re.IGNORECASE
    )

    # Keep the central principle before
    # synthetic scenario-specific context.
    text = re.split(
        r"\s+for\s+",
        text,
        maxsplit=1,
        flags=re.IGNORECASE
    )[0]

    return text.strip(" .;")


df["base_mechanism"] = (
    df["name"]
    .apply(extract_base_name)
    .str.lower()
)

df["clean_principle"] = (
    df["working_principle"]
    .apply(clean_principle)
)

df["scientific_text"] = (
    df["base_mechanism"]
    + ". "
    + df["clean_principle"]
)

if df["scientific_text"].str.strip().eq("").any():
    raise ValueError("Empty scientific text found")

print(
    "Unique base mechanisms:",
    df["base_mechanism"].nunique()
)

print("\nExample cleaned mechanism:")
print(df["scientific_text"].iloc[0])

# -----------------------------------------
# 4. LOAD MODEL
# -----------------------------------------

print("\nLoading SYNAPSE embedding model...")

model = SentenceTransformer(
    str(MODELS / "synapse_similarity_model"),
    device=DEVICE
)

# -----------------------------------------
# 5. GENERATE CLEAN EMBEDDINGS
# -----------------------------------------

print("\nGenerating clean mechanism embeddings...")

embeddings = model.encode(
    df["scientific_text"].tolist(),
    batch_size=BATCH_SIZE,
    normalize_embeddings=True,
    convert_to_numpy=True,
    show_progress_bar=True
).astype(np.float32)

if not np.isfinite(embeddings).all():
    raise ValueError("Invalid embedding values")

print("Embedding shape:", embeddings.shape)

# -----------------------------------------
# 6. SAVE NEW INDEX
# -----------------------------------------

INDEX.mkdir(parents=True, exist_ok=True)

np.save(
    OUTPUT_EMBEDDINGS,
    embeddings
)

df.to_csv(
    OUTPUT_METADATA,
    index=False
)

info = {
    "dataset": SOURCE.name,
    "total_records": int(len(df)),
    "unique_base_mechanisms": int(
        df["base_mechanism"].nunique()
    ),
    "embedding_dimension": int(
        embeddings.shape[1]
    ),
    "embedding_model": "synapse_similarity_model",
    "index_type": "clean_scientific_embeddings",
    "normalized": True
}

with open(
    OUTPUT_INFO,
    "w",
    encoding="utf-8"
) as f:
    json.dump(info, f, indent=4)

# -----------------------------------------
# 7. VERIFY OUTPUT
# -----------------------------------------

saved = np.load(
    OUTPUT_EMBEDDINGS,
    mmap_mode="r"
)

if saved.shape[0] != len(df):
    raise ValueError("Saved index size mismatch")

print("\nSYNAPSE CLEAN MECHANISM INDEX")
print("=" * 50)

print("Total mechanisms:", len(df))
print(
    "Unique mechanisms:",
    df["base_mechanism"].nunique()
)
print("Embedding dimensions:", embeddings.shape[1])
print("Index shape:", saved.shape)

print("\nEmbeddings saved:", OUTPUT_EMBEDDINGS)
print("Metadata saved:", OUTPUT_METADATA)
print("Index information saved:", OUTPUT_INFO)

print("\nSTEP 10.10 COMPLETE")
