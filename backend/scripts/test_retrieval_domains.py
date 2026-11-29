
from pathlib import Path
import numpy as np
import pandas as pd
import torch

from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "indexes"
MODELS = ROOT / "models"
DATA = ROOT / "data" / "processed"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# -----------------------------------------
# 1. TEST PROBLEMS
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
# 2. LOAD INDEX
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

metadata["base_mechanism"] = (
    metadata["name"]
    .fillna("")
    .astype(str)
    .str.split(" — ", n=1)
    .str[0]
    .str.strip()
    .str.lower()
)

# -----------------------------------------
# 3. LOAD MODEL
# -----------------------------------------

print("Device:", DEVICE)
print("Loading SYNAPSE model...")

model = SentenceTransformer(
    str(MODELS / "synapse_similarity_model"),
    device=DEVICE
)

# -----------------------------------------
# 4. TEST EACH DOMAIN
# -----------------------------------------

results = []

for domain, problem in problems.items():

    query = model.encode(
        [problem],
        normalize_embeddings=True,
        convert_to_numpy=True
    )[0]

    scores = embeddings @ query

    ranked = metadata.copy()
    ranked["similarity_score"] = scores

    ranked = (
        ranked
        .sort_values(
            "similarity_score",
            ascending=False
        )
        .drop_duplicates("base_mechanism")
        .head(5)
    )

    print("\n" + "=" * 55)
    print("DOMAIN:", domain)
    print("PROBLEM:", problem)

    for rank, (_, row) in enumerate(
        ranked.iterrows(), 1
    ):

        name = row["base_mechanism"]
        score = float(row["similarity_score"])

        print(
            f"{rank}. {name} | similarity: {score:.4f}"
        )

        results.append({
            "domain": domain,
            "problem": problem,
            "rank": rank,
            "mechanism": name,
            "similarity_score": score
        })

# -----------------------------------------
# 5. SAVE RESULTS
# -----------------------------------------

output = DATA / "retrieval_domain_test.csv"

pd.DataFrame(results).to_csv(
    output,
    index=False
)

print("\nResults saved:", output)
print("STEP 10.5 COMPLETE")
