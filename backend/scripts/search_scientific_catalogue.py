
from pathlib import Path
import re
import numpy as np
import pandas as pd
import torch

from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parents[1]

INDEX = ROOT / "indexes"
MODELS = ROOT / "models"
OUTPUT = ROOT / "data" / "processed"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
TOP_K = 5

print("\nSYNAPSE IMPROVED SCIENTIFIC SEARCH")
print("=" * 60)
print("Device:", DEVICE)

# -----------------------------------------
# 1. LOAD CATALOGUE
# -----------------------------------------

metadata = pd.read_csv(
    INDEX / "scientific_catalogue_metadata.csv"
)

# We will re-embed cleaned texts below rather than
# using embeddings from the original scenario text.

# -----------------------------------------
# 2. CLEAN SCIENTIFIC TEXT
# -----------------------------------------

def clean_description(text):
    if pd.isna(text):
        return ""

    text = str(text).strip()

    text = re.sub(
        r"^Illustrative adaptation of\s+",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"^Hypothetical contextualization for .*?:\s*",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.split(
        r"\s+for\s+urban buildings[;,]",
        text,
        maxsplit=1,
        flags=re.IGNORECASE
    )[0]

    text = re.sub(
        r"\s*Educational example, not a verified scientific finding\.?",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"\s*Not experimentally validated\.?",
        "",
        text,
        flags=re.IGNORECASE
    )

    return text.strip(" .;")

metadata["clean_description"] = (
    metadata["description"].map(clean_description)
)

metadata["clean_retrieval_text"] = (
    metadata["base_name"].fillna("").astype(str)
    + ". "
    + metadata["clean_description"]
)

# -----------------------------------------
# 3. LOAD MODEL
# -----------------------------------------

print("\nLoading SYNAPSE model...")

model = SentenceTransformer(
    str(MODELS / "synapse_similarity_model"),
    device=DEVICE
)

print("Encoding cleaned catalogue...")

embeddings = model.encode(
    metadata["clean_retrieval_text"].tolist(),
    batch_size=32,
    normalize_embeddings=True,
    convert_to_numpy=True,
    show_progress_bar=True
).astype(np.float32)

# -----------------------------------------
# 4. SEARCH FUNCTION
# -----------------------------------------

def search(problem):

    query = model.encode(
        [problem],
        normalize_embeddings=True,
        convert_to_numpy=True
    )[0]

    scores = embeddings @ query

    results = metadata.copy()
    results["similarity_score"] = scores

    # Remove duplicate ideas across categories.
    results["idea_key"] = (
        results["base_name"]
        .fillna("")
        .astype(str)
        .str.lower()
        .str.strip()
    )

    results = (
        results
        .sort_values(
            "similarity_score",
            ascending=False
        )
        .drop_duplicates("idea_key")
        .head(TOP_K)
        .copy()
    )

    return results

# -----------------------------------------
# 5. TEST QUERY
# -----------------------------------------

problem = input(
    "\nEnter a real-world problem: "
).strip()

if not problem:
    raise ValueError("Problem cannot be empty")

results = search(problem)

print("\nTOP UNIQUE SCIENTIFIC MATCHES")
print("=" * 60)

for rank, (_, row) in enumerate(
    results.iterrows(), 1
):
    print(f"\nRank {rank}")
    print("Category:", row["source_table"])
    print("Name:", row["base_name"])
    print("Similarity:", round(
        float(row["similarity_score"]), 4
    ))
    print("Description:", row["clean_description"])
    print("Verification: Not scientifically verified")

# -----------------------------------------
# 6. SAVE RESULTS
# -----------------------------------------

OUTPUT.mkdir(parents=True, exist_ok=True)

path = (
    OUTPUT /
    "improved_scientific_search_results.csv"
)

results.to_csv(path, index=False)

print("\nSaved:", path)
print("\nSTEP 10.15.7 COMPLETE")
