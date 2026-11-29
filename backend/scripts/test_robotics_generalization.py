
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "indexes"
DATA = ROOT / "data" / "processed"
MODEL = ROOT / "models" / "synapse_similarity_model"

OUTPUT = DATA / "robotics_generalization_review.csv"

queries = [
    "How can robots move using fewer mechanical joints?",
    "How can a robot grip fragile objects without damaging them?",
    "How can robotic arms bend without traditional hinges?",
    "How can robots move through narrow and irregular spaces?",
    "How can robotic grippers adapt to different object shapes?"
]

def load_index(prefix):
    metadata = pd.read_csv(
        INDEX / f"{prefix}_metadata.csv",
        dtype=str
    ).fillna("")

    embeddings = np.load(
        INDEX / f"{prefix}_embeddings.npy"
    ).astype(np.float32)

    if len(metadata) != len(embeddings):
        raise ValueError(f"Index mismatch: {prefix}")

    if "mechanism_name" not in metadata.columns:
        raise ValueError("Missing mechanism_name")

    norms = np.linalg.norm(
        embeddings, axis=1, keepdims=True
    )

    if np.any(norms == 0):
        raise ValueError("Zero-length embedding found")

    return metadata, embeddings / norms

meta50, emb50 = load_index("expanded_mechanism")
meta60, emb60 = load_index("expanded_60_mechanism")

device = "cuda" if torch.cuda.is_available() else "cpu"
model = SentenceTransformer(str(MODEL), device=device)

query_vectors = model.encode(
    queries,
    convert_to_numpy=True,
    normalize_embeddings=True
)

records = []

print("\nSYNAPSE ROBOTICS GENERALIZATION TEST")
print("=" * 55)
print("Device:", device)
print("Test queries:", len(queries))

for query, vector in zip(queries, query_vectors):
    print("\nQUERY:", query)

    for version, metadata, embeddings in [
        ("50_mechanisms", meta50, emb50),
        ("60_mechanisms", meta60, emb60)
    ]:
        if embeddings.shape[1] != len(vector):
            raise ValueError("Embedding dimension mismatch")

        scores = embeddings @ vector
        indices = np.argsort(-scores)[:5]

        print(f"\n{version}:")

        for rank, idx in enumerate(indices, 1):
            name = metadata.iloc[idx]["mechanism_name"]
            score = float(scores[idx])

            print(f"{rank}. {name} | {score:.4f}")

            records.append({
                "query": query,
                "index_version": version,
                "rank": rank,
                "mechanism_name": name,
                "cosine_similarity": round(score, 4),
                "verified_relevance": "",
                "scientific_review_notes": "",
                "review_status": "pending_review"
            })

report = pd.DataFrame(records)
report.to_csv(OUTPUT, index=False)

print("\nTotal recommendations:", len(report))
print("Pending reviews:", len(report))
print("Saved:", OUTPUT)
print("\nSTEP 10.16.34 COMPLETE")
