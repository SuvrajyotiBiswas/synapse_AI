
from pathlib import Path
import json
import numpy as np
import pandas as pd
import torch
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parents[1]

SOURCE = (
    ROOT / "data" / "processed"
    / "expanded_60_mechanism_catalogue.csv"
)

MODEL = ROOT / "models" / "synapse_similarity_model"
INDEX = ROOT / "indexes"

INDEX.mkdir(parents=True, exist_ok=True)

EMBEDDINGS = INDEX / "expanded_60_mechanism_embeddings.npy"
METADATA = INDEX / "expanded_60_mechanism_metadata.csv"
INFO = INDEX / "expanded_60_mechanism_index_info.json"

if not SOURCE.exists():
    raise FileNotFoundError(f"Missing catalogue: {SOURCE}")

if not MODEL.exists():
    raise FileNotFoundError(f"Missing model: {MODEL}")

df = pd.read_csv(SOURCE, dtype=str).fillna("")

required = {
    "mechanism_name",
    "scientific_domain",
    "working_principle",
    "source",
    "evidence_status"
}

missing = required - set(df.columns)

if missing:
    raise ValueError(f"Missing columns: {sorted(missing)}")

if df.empty:
    raise ValueError("Catalogue is empty")

texts = (
    df["mechanism_name"].str.strip()
    + ". "
    + df["working_principle"].str.strip()
).tolist()

device = "cuda" if torch.cuda.is_available() else "cpu"

print("\nSYNAPSE 60-MECHANISM EMBEDDING INDEX")
print("=" * 55)

print("Device:", device)
print("Mechanisms:", len(texts))

model = SentenceTransformer(str(MODEL), device=device)

embeddings = model.encode(
    texts,
    batch_size=16,
    convert_to_numpy=True,
    normalize_embeddings=True,
    show_progress_bar=True
)

embeddings = np.asarray(embeddings, dtype=np.float32)

if embeddings.shape[0] != len(df):
    raise ValueError("Embedding count mismatch")

if not np.isfinite(embeddings).all():
    raise ValueError("Non-finite embedding values detected")

np.save(EMBEDDINGS, embeddings)
df.to_csv(METADATA, index=False)

info = {
    "total_mechanisms": len(df),
    "embedding_dimension": int(embeddings.shape[1]),
    "model_path": str(MODEL),
    "device": device,
    "catalogue_type": "experimental_60_mechanisms",
    "scientific_verification": "incomplete"
}

with open(INFO, "w", encoding="utf-8") as f:
    json.dump(info, f, indent=4)

print("\nEmbedding shape:", embeddings.shape)
print("Saved:", EMBEDDINGS)
print("Saved:", METADATA)
print("Saved:", INFO)

print("\nSTEP 10.16.29 COMPLETE")
