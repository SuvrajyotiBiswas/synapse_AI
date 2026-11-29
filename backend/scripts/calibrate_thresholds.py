
from pathlib import Path
import json

import numpy as np
import pandas as pd
import torch
from sentence_transformers import SentenceTransformer
from sklearn.metrics import accuracy_score, f1_score

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "validation_pairs.csv"
MODEL = ROOT / "models" / "synapse_similarity_model"
OUTPUT = ROOT / "models" / "calibrated_thresholds.json"

df = pd.read_csv(DATA)
df = df.dropna(
    subset=["problem_text", "mechanism_text", "review_label"]
).copy()

y = df["review_label"].astype(int).to_numpy()

assert len(df) > 0, "Validation dataset is empty."
assert np.isin(y, [0, 1, 2]).all(), "Invalid labels found."

device = "cuda" if torch.cuda.is_available() else "cpu"
print("Device:", device)

model = SentenceTransformer(str(MODEL), device=device)

a = model.encode(
    df["problem_text"].astype(str).tolist(),
    batch_size=16,
    convert_to_tensor=True,
    show_progress_bar=True
)

b = model.encode(
    df["mechanism_text"].astype(str).tolist(),
    batch_size=16,
    convert_to_tensor=True,
    show_progress_bar=True
)

scores = torch.nn.functional.cosine_similarity(
    a, b, dim=1
).cpu().numpy()

print("\nSimilarity statistics:")
for label in [0, 1, 2]:
    values = scores[y == label]
    if len(values):
        print(
            f"Class {label}: count={len(values)}, "
            f"mean={values.mean():.4f}"
        )

best_f1 = -1
best_accuracy = 0
best_t1 = 0
best_t2 = 0

# Search threshold combinations using validation data only.
for t1 in np.arange(-0.20, 0.91, 0.02):
    for t2 in np.arange(t1 + 0.02, 1.01, 0.02):

        predicted = np.where(
            scores < t1, 0,
            np.where(scores < t2, 1, 2)
        )

        f1 = f1_score(
            y, predicted,
            average="macro",
            zero_division=0
        )
        accuracy = accuracy_score(y, predicted)

        if f1 > best_f1:
            best_f1 = f1
            best_accuracy = accuracy
            best_t1 = float(t1)
            best_t2 = float(t2)

print("\nCALIBRATION COMPLETE")
print("=" * 45)
print("Best threshold 1:", round(best_t1, 4))
print("Best threshold 2:", round(best_t2, 4))
print("Validation macro F1:", round(best_f1, 4))
print("Validation accuracy:", round(best_accuracy, 4))

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with open(OUTPUT, "w", encoding="utf-8") as f:
    json.dump(
        {
            "threshold_0_1": best_t1,
            "threshold_1_2": best_t2,
            "validation_macro_f1": best_f1,
            "validation_accuracy": best_accuracy
        },
        f,
        indent=2
    )

print("\nSaved:", OUTPUT)
