
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "indexes"
DATA = ROOT / "data" / "processed"
MODEL = ROOT / "models" / "synapse_similarity_model"

OUTPUT = DATA / "retrieval_50_vs_60_comparison.csv"

queries = {
    "Robotics": "How can robots move using fewer mechanical joints?",
    "Healthcare": "How can muscle cramps during running be prevented?",
    "Building Cooling": "How can buildings stay cool without air conditioning?",
    "Water": "How can contaminated water be purified efficiently?",
    "Agriculture": "How can crops be protected from excessive heat?"
}

def load_index(prefix):
    metadata = pd.read_csv(
        INDEX / f"{prefix}_metadata.csv",
        dtype=str
    ).fillna("")

    embeddings = np.load(
        INDEX / f"{prefix}_embeddings.npy"
    )

    if len(metadata) != len(embeddings):
        raise ValueError(f"Index mismatch: {prefix}")

    if "mechanism_name" not in metadata.columns:
        raise ValueError("Missing mechanism_name column")

    norms = np.linalg.norm(embeddings, axis=1, keepdims=True)

    if np.any(norms == 0):
        raise ValueError(f"Zero embeddings in {prefix}")

    embeddings = embeddings / norms

    return metadata, embeddings

meta50, emb50 = load_index("expanded_mechanism")
meta60, emb60 = load_index("expanded_60_mechanism")

device = "cuda" if torch.cuda.is_available() else "cpu"
model = SentenceTransformer(str(MODEL), device=device)

query_names = list(queries.keys())
query_texts = list(queries.values())

query_embeddings = model.encode(
    query_texts,
    convert_to_numpy=True,
    normalize_embeddings=True
)

if emb50.shape[1] != emb60.shape[1]:
    raise ValueError("Embedding dimensions differ")

if emb50.shape[1] != query_embeddings.shape[1]:
    raise ValueError("Query and index dimensions differ")

def search(q, metadata, embeddings, top_k=5):
    scores = embeddings @ q
    indices = np.argsort(-scores)[:top_k]

    return [
        (
            metadata.iloc[i]["mechanism_name"],
            float(scores[i])
        )
        for i in indices
    ]

records = []

print("\nSYNAPSE 50 VS 60 MECHANISM RETRIEVAL")
print("=" * 60)
print("Device:", device)
print("50-mechanism index:", len(meta50))
print("60-mechanism index:", len(meta60))

for domain, query, q in zip(
    query_names, query_texts, query_embeddings
):
    results50 = search(q, meta50, emb50)
    results60 = search(q, meta60, emb60)

    print(f"\nDOMAIN: {domain}")
    print("Query:", query)

    for version, results in [
        ("50_mechanisms", results50),
        ("60_mechanisms", results60)
    ]:
        print(f"\n{version.upper()} TOP 5")

        for rank, (name, score) in enumerate(results, 1):
            print(f"{rank}. {name} | {score:.4f}")

            records.append({
                "domain": domain,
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

print("\nTotal comparison records:", len(report))
print("Saved:", OUTPUT)
print("\nSTEP 10.16.30 COMPLETE")
