
from pathlib import Path
import json
import numpy as np
import pandas as pd
import torch
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parents[1]

SOURCE = ROOT / "data" / "processed" / "expanded_mechanism_catalogue.csv"
MODEL = ROOT / "models" / "synapse_similarity_model"
INDEX_DIR = ROOT / "indexes"

INDEX_DIR.mkdir(parents=True, exist_ok=True)

EMBEDDINGS_FILE = INDEX_DIR / "expanded_mechanism_embeddings.npy"
METADATA_FILE = INDEX_DIR / "expanded_mechanism_metadata.csv"
INFO_FILE = INDEX_DIR / "expanded_mechanism_index_info.json"

if not SOURCE.exists():
    raise FileNotFoundError(f"Missing catalogue: {SOURCE}")

if not MODEL.exists():
    raise FileNotFoundError(f"Missing model: {MODEL}")

df = pd.read_csv(SOURCE, dtype=str).fillna("")

required = {
    "mechanism_name",
    "working_principle",
    "scientific_domain",
    "source",
    "evidence_status"
}

missing = required - set(df.columns)

if missing:
    raise ValueError(f"Missing columns: {sorted(missing)}")

# Prepare mechanism descriptions for semantic retrieval
texts = (
    df["mechanism_name"].str.strip()
    + ". "
    + df["working_principle"].str.strip()
).tolist()

device = "cuda" if torch.cuda.is_available() else "cpu"

print("\nSYNAPSE EXPANDED MECHANISM INDEX")
print("=" * 55)
print("Device:", device)
print("Mechanisms:", len(texts))

model = SentenceTransformer(str(MODEL), device=device)

embeddings = model.encode(
    texts,
    batch_size=16,
    show_progress_bar=True,
    convert_to_numpy=True,
    normalize_embeddings=True
)

embeddings = np.asarray(embeddings, dtype=np.float32)

if len(embeddings) != len(df):
    raise ValueError("Embedding count mismatch")

np.save(EMBEDDINGS_FILE, embeddings)
df.to_csv(METADATA_FILE, index=False)

info = {
    "total_mechanisms": len(df),
    "embedding_dimension": int(embeddings.shape[1]),
    "model_path": str(MODEL),
    "device": device,
    "catalogue_type": "experimental_expanded_mechanisms",
    "scientific_verification": "not_complete"
}

with open(INFO_FILE, "w", encoding="utf-8") as f:
    json.dump(info, f, indent=4)

print("\nEmbedding shape:", embeddings.shape)
print("Saved:", EMBEDDINGS_FILE)
print("Saved:", METADATA_FILE)
print("Saved:", INFO_FILE)

print("\nSTEP 10.16.17 COMPLETE")
