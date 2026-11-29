
from pathlib import Path
import numpy as np
import pandas as pd
import joblib
import torch

from sentence_transformers import SentenceTransformer

# -----------------------------------------
# 1. CONFIGURATION
# -----------------------------------------

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "indexes"
MODELS = ROOT / "models"
OUTPUT = ROOT / "data" / "processed"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

TOP_K = 5
SEMANTIC_WEIGHT = 0.40
CLASSIFIER_WEIGHT = 0.60

TEST_PROBLEMS = {
    "Healthcare":
        "How can muscle cramps during running be prevented?",

    "Building Cooling":
        "How can buildings stay cool without air conditioning?",

    "Water Management":
        "How can contaminated water be purified efficiently?",

    "Robotics":
        "How can robots move using fewer mechanical joints?",

    "Agriculture":
        "How can crops be protected from excessive heat?"
}

print("Device:", DEVICE)

# -----------------------------------------
# 2. LOAD MODELS AND INDEX
# -----------------------------------------

print("\nLoading SYNAPSE models...")

model = SentenceTransformer(
    str(MODELS / "synapse_similarity_model"),
    device=DEVICE
)

classifier = joblib.load(
    MODELS / "relevance_classifier_targeted.joblib"
)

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

if "scientific_text" in metadata.columns:
    mechanism_texts = (
        metadata["scientific_text"]
        .fillna("")
        .astype(str)
    )
elif "clean_text" in metadata.columns:
    mechanism_texts = (
        metadata["clean_text"]
        .fillna("")
        .astype(str)
    )
else:
    mechanism_texts = (
        metadata["base_mechanism"].astype(str)
        + ". "
        + metadata["working_principle"].fillna("").astype(str)
    )

# -----------------------------------------
# 3. FEATURE CONSTRUCTION
# -----------------------------------------

def build_features(problem, texts):

    p = model.encode(
        [problem] * len(texts),
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False
    )

    m = model.encode(
        texts,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False
    )

    cosine = np.sum(p * m, axis=1, keepdims=True)

    return np.hstack([
        np.abs(p - m),
        p * m,
        cosine
    ]).astype(np.float32)

# -----------------------------------------
# 4. SEARCH AND RERANK
# -----------------------------------------

def evaluate_problem(problem):

    query = model.encode(
        [problem],
        normalize_embeddings=True,
        convert_to_numpy=True
    )[0]

    similarity = np.asarray(embeddings @ query).ravel()

    candidates = metadata.copy()
    candidates["semantic_score"] = similarity

    candidates = (
        candidates
        .sort_values("semantic_score", ascending=False)
        .drop_duplicates("base_mechanism")
        .copy()
    )

    original = candidates.head(TOP_K).copy()

    texts = mechanism_texts.loc[candidates.index].tolist()

    features = build_features(problem, texts)

    probabilities = classifier.predict_proba(features)
    classes = list(classifier.classes_)

    if not all(c in classes for c in [0, 1, 2]):
        raise ValueError("Expected classifier classes 0, 1, 2")

    p1 = probabilities[:, classes.index(1)]
    p2 = probabilities[:, classes.index(2)]

    relevance = 0.5 * p1 + p2

    semantic_normalized = np.clip(
        (candidates["semantic_score"].to_numpy() + 1) / 2,
        0, 1
    )

    candidates["classifier_score"] = relevance

    candidates["final_score"] = (
        SEMANTIC_WEIGHT * semantic_normalized
        + CLASSIFIER_WEIGHT * relevance
    )

    candidates["predicted_class"] = (
        classifier.classes_[
            np.argmax(probabilities, axis=1)
        ]
    )

    reranked = (
        candidates
        .sort_values("final_score", ascending=False)
        .head(TOP_K)
        .copy()
    )

    return original, reranked

# -----------------------------------------
# 5. EVALUATE FIVE DOMAINS
# -----------------------------------------

rows = []

for domain, problem in TEST_PROBLEMS.items():

    print("\n" + "=" * 65)
    print("DOMAIN:", domain)
    print("PROBLEM:", problem)

    original, reranked = evaluate_problem(problem)

    print("\nCLEAN SEMANTIC TOP 5")

    for rank, (_, row) in enumerate(
        original.iterrows(), 1
    ):
        print(
            f"{rank}. {row['base_mechanism']} "
            f"| similarity={row['semantic_score']:.4f}"
        )

        rows.append({
            "domain": domain,
            "problem": problem,
            "method": "clean_semantic",
            "rank": rank,
            "mechanism": row["base_mechanism"],
            "semantic_score": row["semantic_score"],
            "classifier_score": np.nan,
            "final_score": np.nan,
            "predicted_class": np.nan,
            "human_label": ""
        })

    print("\nCLASSIFIER RERANKED TOP 5")

    for rank, (_, row) in enumerate(
        reranked.iterrows(), 1
    ):
        print(
            f"{rank}. {row['base_mechanism']} "
            f"| final={row['final_score']:.4f} "
            f"| predicted_class={row['predicted_class']}"
        )

        rows.append({
            "domain": domain,
            "problem": problem,
            "method": "classifier_reranked",
            "rank": rank,
            "mechanism": row["base_mechanism"],
            "semantic_score": row["semantic_score"],
            "classifier_score": row["classifier_score"],
            "final_score": row["final_score"],
            "predicted_class": row["predicted_class"],
            "human_label": ""
        })

# -----------------------------------------
# 6. SAVE COMPARISON
# -----------------------------------------

OUTPUT.mkdir(parents=True, exist_ok=True)

result = pd.DataFrame(rows)

path = OUTPUT / "scientific_reranking_evaluation.csv"
result.to_csv(path, index=False)

print("\n" + "=" * 65)
print("Total comparison rows:", len(result))
print("Saved:", path)
print("\nSTEP 10.13 COMPLETE")
