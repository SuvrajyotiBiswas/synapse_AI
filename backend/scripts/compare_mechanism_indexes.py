
from pathlib import Path

import numpy as np
import pandas as pd
import torch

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

print("Device:", DEVICE)

# -----------------------------------------
# 2. LOAD BOTH INDEXES
# -----------------------------------------

indexes = {}

for name, suffix in [
    ("Original", ""),
    ("Clean", "_clean")
]:
    metadata = pd.read_csv(
        INDEX / f"mechanism_metadata{suffix}.csv",
        low_memory=False
    )

    embeddings = np.load(
        INDEX / f"mechanism_embeddings{suffix}.npy",
        mmap_mode="r"
    )

    if len(metadata) != len(embeddings):
        raise ValueError(f"{name} index size mismatch")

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

    indexes[name] = (metadata, embeddings)

    print(
        f"{name}: {len(metadata)} records, "
        f"{metadata['base_mechanism'].nunique()} mechanisms"
    )

# -----------------------------------------
# 3. LOAD SYNAPSE MODEL
# -----------------------------------------

print("\nLoading SYNAPSE model...")

model = SentenceTransformer(
    str(MODELS / "synapse_similarity_model"),
    device=DEVICE
)

# -----------------------------------------
# 4. TEST PROBLEMS
# -----------------------------------------

problems = {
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

# -----------------------------------------
# 5. COMPARE RETRIEVAL
# -----------------------------------------

results = []

for domain, problem in problems.items():

    print("\n" + "=" * 60)
    print("DOMAIN:", domain)
    print("PROBLEM:", problem)

    query = model.encode(
        [problem],
        normalize_embeddings=True,
        convert_to_numpy=True
    )[0]

    for index_name, (metadata, embeddings) in indexes.items():

        if query.shape[0] != embeddings.shape[1]:
            raise ValueError("Embedding dimension mismatch")

        scores = np.asarray(
            embeddings @ query
        ).reshape(-1)

        # Select the best-scoring row per base mechanism.
        candidates = pd.DataFrame({
            "row_index": np.arange(len(metadata)),
            "score": scores,
            "base_mechanism": metadata[
                "base_mechanism"
            ].to_numpy()
        })

        top = (
            candidates
            .sort_values("score", ascending=False)
            .drop_duplicates("base_mechanism")
            .head(TOP_K)
        )

        print(f"\n{index_name.upper()} INDEX")

        for rank, row in enumerate(
            top.itertuples(index=False), 1
        ):
            idx = int(row.row_index)
            record = metadata.iloc[idx]

            print(
                f"{rank}. {row.base_mechanism} "
                f"| similarity: {row.score:.4f}"
            )

            results.append({
                "domain": domain,
                "problem": problem,
                "index_type": index_name,
                "rank": rank,
                "mechanism_id": record["mechanism_id"],
                "base_mechanism": row.base_mechanism,
                "similarity_score": float(row.score)
            })

# -----------------------------------------
# 6. SAVE COMPARISON
# -----------------------------------------

DATA.mkdir(parents=True, exist_ok=True)

output = DATA / "mechanism_index_comparison.csv"

pd.DataFrame(results).to_csv(
    output,
    index=False
)

print("\nComparison saved:", output)
print("STEP 10.11 COMPLETE")
