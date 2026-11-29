
from pathlib import Path
import numpy as np
import pandas as pd
import torch
import joblib

from sentence_transformers import SentenceTransformer

# -----------------------------------------
# 1. CONFIGURATION
# -----------------------------------------

ROOT = Path(__file__).resolve().parents[1]

INDEX = ROOT / "indexes"
MODELS = ROOT / "models"
DATA = ROOT / "data" / "processed"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

TOP_K = 5
CANDIDATE_K = 40

SEMANTIC_WEIGHT = 0.40
CLASSIFIER_WEIGHT = 0.60

print("Device:", DEVICE)

# -----------------------------------------
# 2. LOAD CLEAN INDEX
# -----------------------------------------

print("\nLoading clean mechanism index...")

metadata = pd.read_csv(
    INDEX / "mechanism_metadata_clean.csv",
    low_memory=False
)

embeddings = np.load(
    INDEX / "mechanism_embeddings_clean.npy",
    mmap_mode="r"
)

if len(metadata) != len(embeddings):
    raise ValueError("Index size mismatch")

required = [
    "name",
    "mechanism_id",
    "working_principle"
]

missing = set(required) - set(metadata.columns)

if missing:
    raise ValueError(f"Missing metadata columns: {missing}")

if "base_mechanism" not in metadata.columns:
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
# 3. LOAD MODELS
# -----------------------------------------

print("\nLoading SYNAPSE embedding model...")

model = SentenceTransformer(
    str(MODELS / "synapse_similarity_model"),
    device=DEVICE
)

print("Loading relevance classifier...")

classifier = joblib.load(
    MODELS / "relevance_classifier_targeted.joblib"
)

# -----------------------------------------
# 4. BUILD CLASSIFIER FEATURES
# -----------------------------------------

def make_features(problem, mechanism_texts):

    problems = [problem] * len(mechanism_texts)

    p = model.encode(
        problems,
        batch_size=16,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False
    )

    m = model.encode(
        mechanism_texts,
        batch_size=16,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False
    )

    cosine = np.sum(
        p * m,
        axis=1,
        keepdims=True
    )

    return np.hstack([
        np.abs(p - m),
        p * m,
        cosine
    ]).astype(np.float32)

# -----------------------------------------
# 5. RETRIEVAL AND RERANKING
# -----------------------------------------

def search(problem, top_k=TOP_K):

    if not problem.strip():
        raise ValueError("Problem cannot be empty")

    query = model.encode(
        [problem],
        normalize_embeddings=True,
        convert_to_numpy=True
    )[0]

    if query.shape[0] != embeddings.shape[1]:
        raise ValueError("Embedding dimension mismatch")

    similarity = np.asarray(
        embeddings @ query
    ).reshape(-1)

    # Retrieve best variation of each mechanism.
    candidates = metadata.copy()
    candidates["semantic_score"] = similarity

    candidates = (
        candidates
        .sort_values(
            "semantic_score",
            ascending=False
        )
        .drop_duplicates(
            subset=["base_mechanism"]
        )
        .head(CANDIDATE_K)
        .copy()
    )

    # Use clean scientific text for reranking.
    if "clean_text" in candidates.columns:
        mechanism_texts = (
            candidates["clean_text"]
            .fillna("")
            .astype(str)
            .tolist()
        )
    else:
        mechanism_texts = (
            candidates["base_mechanism"].astype(str)
            + ". "
            + candidates["working_principle"]
            .fillna("")
            .astype(str)
        ).tolist()

    features = make_features(
        problem,
        mechanism_texts
    )

    probabilities = classifier.predict_proba(features)

    classes = list(classifier.classes_)

    if not all(c in classes for c in [0, 1, 2]):
        raise ValueError(
            "Classifier must support classes 0, 1, 2"
        )

    p0 = probabilities[:, classes.index(0)]
    p1 = probabilities[:, classes.index(1)]
    p2 = probabilities[:, classes.index(2)]

    # Expected relevance on a 0-to-1 scale.
    relevance_score = 0.5 * p1 + p2

    # Cosine similarity normalized to [0, 1].
    semantic_normalized = np.clip(
        (candidates["semantic_score"].to_numpy() + 1) / 2,
        0,
        1
    )

    candidates["prob_not_relevant"] = p0
    candidates["prob_partially_relevant"] = p1
    candidates["prob_strongly_relevant"] = p2

    candidates["relevance_score"] = relevance_score

    candidates["final_score"] = (
        SEMANTIC_WEIGHT * semantic_normalized
        + CLASSIFIER_WEIGHT * relevance_score
    )

    candidates["predicted_label"] = (
        classifier.classes_[np.argmax(probabilities, axis=1)]
    )

    candidates["review_status"] = (
        "Requires scientific relevance verification"
    )

    return (
        candidates
        .sort_values("final_score", ascending=False)
        .head(top_k)
        .copy()
    )

# -----------------------------------------
# 6. USER INPUT
# -----------------------------------------

print("\nSYNAPSE SCIENTIFIC RERANKING")
print("=" * 55)

problem = input(
    "\nEnter a real-world problem: "
).strip()

results = search(problem)

# -----------------------------------------
# 7. DISPLAY RESULTS
# -----------------------------------------

print("\nTOP RERANKED SCIENTIFIC MECHANISMS")
print("=" * 55)

for rank, (_, row) in enumerate(
    results.iterrows(), 1
):
    print(f"\nRank {rank}")
    print("-" * 45)

    print("Mechanism:", row["base_mechanism"])
    print("ID:", row["mechanism_id"])

    print(
        "Semantic similarity:",
        round(float(row["semantic_score"]), 4)
    )

    print(
        "Classifier relevance:",
        round(float(row["relevance_score"]), 4)
    )

    print(
        "Final score:",
        round(float(row["final_score"]), 4)
    )

    print(
        "Predicted relevance class:",
        int(row["predicted_label"])
    )

    print("Status:", row["review_status"])

# -----------------------------------------
# 8. SAVE RESULTS
# -----------------------------------------

DATA.mkdir(parents=True, exist_ok=True)

output = DATA / "reranked_mechanism_results.csv"

results.to_csv(output, index=False)

print("\nResults saved:", output)
print("\nSTEP 10.12 COMPLETE")
