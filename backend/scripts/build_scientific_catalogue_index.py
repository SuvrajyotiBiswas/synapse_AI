
from pathlib import Path
import json
import numpy as np
import pandas as pd
import torch

from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "data" / "processed"
MODELS = ROOT / "models"
INDEX = ROOT / "indexes"

INDEX.mkdir(parents=True, exist_ok=True)

CATALOGUE = DATA / "scientific_retrieval_catalogue.csv"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

print("\nSYNAPSE SCIENTIFIC CATALOGUE INDEX")
print("=" * 60)
print("Device:", DEVICE)

# ------------------------------------------
# 1. LOAD CATALOGUE
# ------------------------------------------

df = pd.read_csv(CATALOGUE)

required = [
    "source_table",
    "record_id",
    "base_name",
    "retrieval_text"
]

missing = set(required) - set(df.columns)

if missing:
    raise ValueError(f"Missing columns: {missing}")

df = df.dropna(subset=["retrieval_text"]).copy()

df["retrieval_text"] = (
    df["retrieval_text"]
    .astype(str)
    .str.strip()
)

df = df[df["retrieval_text"].ne("")]

print("\nCatalogue entries:", len(df))

print("\nRecords by category:")
print(df["source_table"].value_counts())

# ------------------------------------------
# 2. LOAD MODEL
# ------------------------------------------

print("\nLoading SYNAPSE embedding model...")

model = SentenceTransformer(
    str(MODELS / "synapse_similarity_model"),
    device=DEVICE
)

# ------------------------------------------
# 3. GENERATE EMBEDDINGS
# ------------------------------------------

print("\nGenerating scientific embeddings...")

embeddings = model.encode(
    df["retrieval_text"].tolist(),
    batch_size=32,
    normalize_embeddings=True,
    convert_to_numpy=True,
    show_progress_bar=True
).astype(np.float32)

print("\nEmbedding shape:", embeddings.shape)

# ------------------------------------------
# 4. SAVE INDEX
# ------------------------------------------

embedding_path = INDEX / "scientific_catalogue_embeddings.npy"
metadata_path = INDEX / "scientific_catalogue_metadata.csv"
info_path = INDEX / "scientific_catalogue_index_info.json"

np.save(embedding_path, embeddings)

df.to_csv(metadata_path, index=False)

info = {
    "total_entries": len(df),
    "embedding_dimension": embeddings.shape[1],
    "device_used": DEVICE,
    "source_counts": {
        str(k): int(v)
        for k, v in df["source_table"].value_counts().items()
    },
    "model_path": str(
        MODELS / "synapse_similarity_model"
    ),
    "scientific_verification": "not_verified"
}

with open(info_path, "w", encoding="utf-8") as f:
    json.dump(info, f, indent=4)

print("\nSaved:")
print(embedding_path)
print(metadata_path)
print(info_path)

print("\nSTEP 10.15.5 COMPLETE")
