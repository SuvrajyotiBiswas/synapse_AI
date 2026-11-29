
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
INDEX = ROOT / "indexes"
MODEL = ROOT / "models" / "synapse_similarity_model"

OLD = DATA / "mechanism_expansion_queue.csv"
NEW_META = INDEX / "expanded_mechanism_metadata.csv"
NEW_EMB = INDEX / "expanded_mechanism_embeddings.npy"
OUTPUT = DATA / "expanded_retrieval_comparison.csv"

old = pd.read_csv(OLD, dtype=str).fillna("")
new = pd.read_csv(NEW_META, dtype=str).fillna("")
new_embeddings = np.load(NEW_EMB)

if len(new) != len(new_embeddings):
    raise ValueError("Expanded metadata and embeddings do not match")

device = "cuda" if torch.cuda.is_available() else "cpu"
model = SentenceTransformer(str(MODEL), device=device)

# Re-embed original mechanisms using the same text format
# and model as the expanded index for a fair comparison.
old_texts = (
    old["mechanism_name"].str.strip()
    + ". "
    + old["existing_description"].str.strip()
).tolist()

old_embeddings = model.encode(
    old_texts,
    convert_to_numpy=True,
    normalize_embeddings=True,
    show_progress_bar=True
)

old_embeddings = np.asarray(old_embeddings, dtype=np.float32)

queries = {
    "Healthcare": "How can muscle cramps during running be prevented?",
    "Building Cooling": "How can buildings stay cool without air conditioning?",
    "Water": "How can contaminated water be purified efficiently?",
    "Robotics": "How can robots move using fewer mechanical joints?",
    "Agriculture": "How can crops be protected from excessive heat?"
}

def search(query, metadata, embeddings, top_k=5):
    q = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )[0]

    scores = embeddings @ q
    indices = np.argsort(scores)[::-1][:top_k]

    return [
        (metadata.iloc[i]["mechanism_name"], float(scores[i]))
        for i in indices
    ]

records = []

print("\nSYNAPSE ORIGINAL VS EXPANDED RETRIEVAL")
print("=" * 65)
print("Device:", device)
print("Original mechanisms:", len(old))
print("Expanded mechanisms:", len(new))

for domain, query in queries.items():
    original = search(query, old, old_embeddings)
    expanded = search(query, new, new_embeddings)

    print(f"\nDOMAIN: {domain}")
    print("Query:", query)

    print("\nORIGINAL TOP 5")
    for rank, (name, score) in enumerate(original, 1):
        print(f"{rank}. {name} | {score:.4f}")

    print("\nEXPANDED TOP 5")
    for rank, (name, score) in enumerate(expanded, 1):
        print(f"{rank}. {name} | {score:.4f}")

    for version, results in [
        ("original", original),
        ("expanded", expanded)
    ]:
        for rank, (name, score) in enumerate(results, 1):
            records.append({
                "domain": domain,
                "query": query,
                "index_version": version,
                "rank": rank,
                "mechanism_name": name,
                "cosine_similarity": round(score, 4)
            })

pd.DataFrame(records).to_csv(OUTPUT, index=False)

print("\nSaved:", OUTPUT)
print("\nSTEP 10.16.18 COMPLETE")