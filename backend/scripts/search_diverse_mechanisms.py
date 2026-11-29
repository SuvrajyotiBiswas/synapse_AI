
from pathlib import Path
import numpy as np
import pandas as pd
import torch

from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import TfidfVectorizer

# -----------------------------------------
# 1. CONFIGURATION
# -----------------------------------------

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "indexes"
MODELS = ROOT / "models"
DATA = ROOT / "data" / "processed"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

TOP_K = 5
SEMANTIC_WEIGHT = 0.75
KEYWORD_WEIGHT = 0.25

print("Device:", DEVICE)

# -----------------------------------------
# 2. LOAD MECHANISM INDEX
# -----------------------------------------

metadata = pd.read_csv(
    INDEX / "mechanism_metadata.csv",
    low_memory=False
)

embeddings = np.load(
    INDEX / "mechanism_embeddings.npy",
    mmap_mode="r"
)

if len(metadata) != len(embeddings):
    raise ValueError("Index size mismatch")

if embeddings.ndim != 2:
    raise ValueError("Invalid embedding dimensions")

required = [
    "name",
    "mechanism_id",
    "working_principle"
]

missing = set(required) - set(metadata.columns)

if missing:
    raise ValueError(f"Missing columns: {missing}")

metadata["base_mechanism"] = (
    metadata["name"]
    .fillna("")
    .astype(str)
    .str.split(" — ", n=1)
    .str[0]
    .str.strip()
    .str.lower()
)

print("Indexed records:", len(metadata))
print(
    "Unique mechanisms:",
    metadata["base_mechanism"].nunique()
)

# -----------------------------------------
# 3. BUILD KEYWORD INDEX
# -----------------------------------------

print("\nBuilding TF-IDF keyword index...")

keyword_text = metadata["base_mechanism"].tolist()

vectorizer = TfidfVectorizer(
    stop_words="english",
    ngram_range=(1, 2),
    sublinear_tf=True
)

keyword_matrix = vectorizer.fit_transform(
    keyword_text
)

print("Keyword index ready")
print("Keyword matrix shape:", keyword_matrix.shape)

# -----------------------------------------
# 4. LOAD EMBEDDING MODEL
# -----------------------------------------

print("\nLoading SYNAPSE embedding model...")

model = SentenceTransformer(
    str(MODELS / "synapse_similarity_model"),
    device=DEVICE
)

# -----------------------------------------
# 5. HYBRID SEARCH FUNCTION
# -----------------------------------------

def search(problem, top_k=TOP_K):

    if not isinstance(problem, str) or not problem.strip():
        raise ValueError("Problem cannot be empty")

    if top_k < 1:
        raise ValueError("top_k must be positive")

    # Generate semantic query embedding
    query_embedding = model.encode(
        [problem],
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False
    )[0]

    if query_embedding.shape[0] != embeddings.shape[1]:
        raise ValueError("Embedding dimension mismatch")

    # Calculate semantic similarity
    semantic_scores = np.asarray(
        embeddings @ query_embedding
    ).reshape(-1)

    # -------------------------------------
    # TF-IDF KEYWORD MATCHING
    # -------------------------------------

    query_tfidf = vectorizer.transform([problem])

    # FIX: use query_tfidf consistently
    keyword_scores = (
        keyword_matrix @ query_tfidf.T
    ).toarray().reshape(-1)

    # -------------------------------------
    # NORMALIZE SEMANTIC SCORES
    # -------------------------------------

    semantic_normalized = np.clip(
        (semantic_scores + 1.0) / 2.0,
        0.0,
        1.0
    )

    # -------------------------------------
    # HYBRID RANKING
    # -------------------------------------

    hybrid_scores = (
        SEMANTIC_WEIGHT * semantic_normalized
        + KEYWORD_WEIGHT * keyword_scores
    )

    # -------------------------------------
    # PREPARE RESULTS
    # -------------------------------------

    results = metadata.copy()

    results["similarity_score"] = semantic_scores
    results["keyword_score"] = keyword_scores
    results["hybrid_score"] = hybrid_scores

    # Rank mechanisms using hybrid score
    results = results.sort_values(
        ["hybrid_score", "similarity_score"],
        ascending=[False, False],
        kind="stable"
    )

    # Keep one variation per base mechanism
    results = results.drop_duplicates(
        subset=["base_mechanism"],
        keep="first"
    )

    results = results.head(top_k).copy()

    results["rank"] = np.arange(1, len(results) + 1)

    # Scores are not proof of scientific relevance
    results["review_status"] = (
        "Requires scientific relevance verification"
    )

    return results

# -----------------------------------------
# 6. USER INPUT
# -----------------------------------------

print("\nSYNAPSE HYBRID MECHANISM SEARCH")
print("=" * 55)

problem = input(
    "\nEnter a real-world problem: "
).strip()

if not problem:
    raise ValueError("Problem cannot be empty")

results = search(problem, TOP_K)

# -----------------------------------------
# 7. DISPLAY RESULTS
# -----------------------------------------

print("\nTOP HYBRID-RANKED MECHANISMS")
print("=" * 55)

for _, row in results.iterrows():

    print(f"\nRank {int(row['rank'])}")
    print("-" * 45)

    print("Mechanism:", row["base_mechanism"])
    print("ID:", row["mechanism_id"])

    print(
        "Semantic similarity:",
        round(float(row["similarity_score"]), 4)
    )

    print(
        "Keyword score:",
        round(float(row["keyword_score"]), 4)
    )

    print(
        "Hybrid score:",
        round(float(row["hybrid_score"]), 4)
    )

    print(
        "Working principle:",
        str(row["working_principle"])[:300]
    )

    print("Status:", row["review_status"])

# -----------------------------------------
# 8. SAVE RESULTS
# -----------------------------------------

DATA.mkdir(parents=True, exist_ok=True)

output = DATA / "hybrid_mechanism_results.csv"

results.to_csv(output, index=False)

print("\nResults saved:", output)
print("\nSTEP 10.9 COMPLETE")
