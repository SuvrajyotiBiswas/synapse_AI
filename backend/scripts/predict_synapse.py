
from pathlib import Path
import pandas as pd
import torch
from sentence_transformers import SentenceTransformer, util

ROOT = Path(__file__).resolve().parents[1]

MODEL_PATH = ROOT / "models" / "synapse_similarity_model"
DATA_PATH = ROOT / "data" / "processed" / "training_candidates.csv"

device = "cuda" if torch.cuda.is_available() else "cpu"

print("Loading SYNAPSE AI model...")
model = SentenceTransformer(str(MODEL_PATH), device=device)

# Load scientific mechanisms from the prepared dataset
df = pd.read_csv(DATA_PATH)

required = ["mechanism_id", "mechanism_text"]
missing = set(required) - set(df.columns)

if missing:
    raise ValueError(f"Missing columns: {missing}")

df = df.dropna(subset=required).copy()

# Remove repeated mechanism IDs
df = df.drop_duplicates(subset=["mechanism_id"])

# Remove identical descriptions
df = df.drop_duplicates(subset=["mechanism_text"])

# Remove variations of the same named mechanism
df["mechanism_name"] = (
    df["mechanism_text"]
    .astype(str)
    .str.split("—", n=1)
    .str[0]
    .str.strip()
    .str.lower()
)

df = df.drop_duplicates(subset=["mechanism_name"])
df = df.reset_index(drop=True)

print("Scientific mechanisms loaded:", len(df))
print("Device:", device)

# Encode mechanisms once
mechanism_embeddings = model.encode(
    df["mechanism_text"].astype(str).tolist(),
    convert_to_tensor=True,
    batch_size=32,
    show_progress_bar=True,
)

def recommend(problem, top_k=5):
    problem_embedding = model.encode(
        problem,
        convert_to_tensor=True,
    )

    scores = util.cos_sim(
        problem_embedding,
        mechanism_embeddings
    )[0]

    top_k = min(top_k, len(df))

    values, indices = torch.topk(scores, k=top_k)

    print("\nTOP SCIENTIFIC MECHANISMS")
    print("=" * 55)

    for rank, (score, index) in enumerate(
        zip(values.tolist(), indices.tolist()), start=1
    ):
        row = df.iloc[index]

        print(f"\nRank {rank}")
        print("Mechanism ID:", row["mechanism_id"])
        print("Mechanism:", row["mechanism_text"])
        print("Similarity:", round(float(score), 4))


while True:
    problem = input("\nEnter a real-world problem (or exit): ").strip()

    if problem.lower() == "exit":
        break

    if not problem:
        continue

    recommend(problem)
