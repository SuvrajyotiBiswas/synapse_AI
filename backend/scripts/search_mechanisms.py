
from pathlib import Path
import numpy as np
import pandas as pd
import torch

from sentence_transformers import SentenceTransformer

# -----------------------------------------
# 1. PATHS
# -----------------------------------------

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"
INDEX = ROOT / "indexes"

EMBEDDINGS = INDEX / "mechanism_embeddings.npy"
METADATA = INDEX / "mechanism_metadata.csv"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

print("Device:", DEVICE)

# -----------------------------------------
# 2. LOAD SEARCH INDEX
# -----------------------------------------

print("\nLoading mechanism index...")

embeddings = np.load(
    EMBEDDINGS,
    mmap_mode="r"
)

metadata = pd.read_csv(
    METADATA,
    low_memory=False
)

if len(metadata) != len(embeddings):
    raise ValueError("Index and metadata mismatch")

print("Indexed mechanisms:", len(metadata))

# -----------------------------------------
# 3. LOAD SYNAPSE MODEL
# -----------------------------------------

print("\nLoading SYNAPSE embedding model...")

model = SentenceTransformer(
    str(MODELS / "synapse_similarity_model"),
    device=DEVICE
)

if model.get_sentence_embedding_dimension() != embeddings.shape[1]:
    raise ValueError("Embedding dimension mismatch")

# -----------------------------------------
# 4. SEMANTIC SEARCH FUNCTION
# -----------------------------------------

def search_mechanisms(problem, top_k=5):

    query = model.encode(
        [problem],
        normalize_embeddings=True,
        convert_to_numpy=True
    )[0]

    # Embeddings are already normalized.
    # Their dot product equals cosine similarity.
    scores = embeddings @ query

    k = min(top_k, len(scores))

    top_indices = np.argpartition(
        scores,
        -k
    )[-k:]

    top_indices = top_indices[
        np.argsort(scores[top_indices])[::-1]
    ]

    results = metadata.iloc[top_indices].copy()

    results["similarity_score"] = scores[top_indices]

    return results

# -----------------------------------------
# 5. USER INPUT
# -----------------------------------------

print("\nSYNAPSE SCIENTIFIC MECHANISM SEARCH")
print("=" * 55)

problem = input(
    "\nEnter a real-world problem: "
).strip()

if not problem:
    raise ValueError("Problem cannot be empty")

print("\nSearching 50,000 scientific mechanisms...")

results = search_mechanisms(problem, top_k=5)

# -----------------------------------------
# 6. DISPLAY RESULTS
# -----------------------------------------

print("\nTOP 5 MATCHING MECHANISMS")
print("=" * 55)

for rank, (_, row) in enumerate(
    results.iterrows(), start=1
):

    print(f"\nRank {rank}")
    print("-" * 45)

    print("Mechanism ID:", row["mechanism_id"])
    print("Name:", row["name"])

    if "discipline" in row.index:
        print("Discipline:", row["discipline"])

    print(
        "Similarity:",
        round(float(row["similarity_score"]), 4)
    )

    print(
        "Working principle:",
        str(row["working_principle"])[:350]
    )

# -----------------------------------------
# 7. SAVE RESULTS
# -----------------------------------------

OUTPUT = ROOT / "data" / "processed" / \
    "mechanism_search_results.csv"

results.to_csv(OUTPUT, index=False)

print("\nResults saved:", OUTPUT)
print("\nSTEP 10.2 COMPLETE")
