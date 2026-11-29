
from pathlib import Path
import random

import numpy as np
import pandas as pd
import torch

from sentence_transformers import (
    SentenceTransformer,
    InputExample,
    losses,
)
from torch.utils.data import DataLoader

# ---------------------------------------
# 1. CONFIGURATION
# ---------------------------------------

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"
MODEL_DIR = ROOT / "models" / "synapse_similarity_model"

BASE_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

BATCH_SIZE = 8
EPOCHS = 3
LEARNING_RATE = 2e-5
SEED = 42

random.seed(SEED)
np.random.seed(SEED)
torch.manual_seed(SEED)

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

print("Device:", DEVICE)
if DEVICE == "cuda":
    print("GPU:", torch.cuda.get_device_name(0))

# ---------------------------------------
# 2. LOAD DATA
# ---------------------------------------

train = pd.read_csv(DATA_DIR / "train_pairs.csv")
validation = pd.read_csv(DATA_DIR / "validation_pairs.csv")

required = ["problem_text", "mechanism_text", "review_label"]

for name, df in [("train", train), ("validation", validation)]:
    missing = set(required) - set(df.columns)
    if missing:
        raise ValueError(f"{name} missing columns: {missing}")

    if df[required].isna().any().any():
        raise ValueError(f"{name} contains missing training values")

    if not df["review_label"].isin([0, 1, 2]).all():
        raise ValueError(f"{name} has invalid labels")

print("Training samples:", len(train))
print("Validation samples:", len(validation))
print("Training label counts:")
print(train["review_label"].value_counts().sort_index())

# ---------------------------------------
# 3. CONVERT LABELS
# ---------------------------------------

# 0 -> 0.0, 1 -> 0.5, 2 -> 1.0
# These are training targets, not calibrated probabilities.

examples = [
    InputExample(
        texts=[str(row.problem_text), str(row.mechanism_text)],
        label=float(row.review_label) / 2.0,
    )
    for row in train.itertuples(index=False)
]

loader = DataLoader(
    examples,
    shuffle=True,
    batch_size=BATCH_SIZE,
)

# ---------------------------------------
# 4. LOAD PRETRAINED MODEL
# ---------------------------------------

print("Loading base model:", BASE_MODEL)

model = SentenceTransformer(BASE_MODEL, device=DEVICE)

train_loss = losses.CosineSimilarityLoss(model)

# ---------------------------------------
# 5. TRAIN MODEL
# ---------------------------------------

print("Starting SYNAPSE model training...")

warmup_steps = max(1, int(len(loader) * EPOCHS * 0.1))

model.fit(
    train_objectives=[(loader, train_loss)],
    epochs=EPOCHS,
    warmup_steps=warmup_steps,
    optimizer_params={"lr": LEARNING_RATE},
    output_path=str(MODEL_DIR),
    show_progress_bar=True,
)

print("Training completed!")
print("Model saved at:", MODEL_DIR)

# ---------------------------------------
# 6. QUICK VALIDATION CHECK
# ---------------------------------------

model = SentenceTransformer(str(MODEL_DIR), device=DEVICE)

problem_embeddings = model.encode(
    validation["problem_text"].astype(str).tolist(),
    convert_to_tensor=True,
    show_progress_bar=False,
)

mechanism_embeddings = model.encode(
    validation["mechanism_text"].astype(str).tolist(),
    convert_to_tensor=True,
    show_progress_bar=False,
)

scores = torch.nn.functional.cosine_similarity(
    problem_embeddings,
    mechanism_embeddings,
).cpu().numpy()

targets = validation["review_label"].to_numpy() / 2.0

mae = float(np.mean(np.abs(scores - targets)))

print("Validation MAE:", round(mae, 4))
print("Validation examples:", len(validation))
