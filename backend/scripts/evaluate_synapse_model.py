
from pathlib import Path
import json

import numpy as np
import pandas as pd
import torch

from sentence_transformers import SentenceTransformer
from sklearn.metrics import (
    mean_absolute_error,
    confusion_matrix,
    classification_report,
    accuracy_score,
)

# --------------------------------------------------
# 1. PATH CONFIGURATION
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "data" / "processed" / "test_pairs.csv"
MODEL = ROOT / "models" / "synapse_similarity_model"
THRESHOLDS = ROOT / "models" / "calibrated_thresholds.json"

device = "cuda" if torch.cuda.is_available() else "cpu"

# --------------------------------------------------
# 2. LOAD TRAINED MODEL
# --------------------------------------------------

print("Loading trained SYNAPSE model...")

model = SentenceTransformer(str(MODEL), device=device)

print("Device:", device)

# --------------------------------------------------
# 3. LOAD TEST DATA
# --------------------------------------------------

test = pd.read_csv(DATA)

required = [
    "problem_text",
    "mechanism_text",
    "review_label",
]

test = test.dropna(subset=required).copy()

test["review_label"] = pd.to_numeric(
    test["review_label"],
    errors="raise"
).astype(int)

assert test["review_label"].isin([0, 1, 2]).all()

print("Test examples:", len(test))

# --------------------------------------------------
# 4. LOAD CALIBRATED THRESHOLDS
# --------------------------------------------------

print("\nLoading calibrated thresholds...")

with open(THRESHOLDS, "r", encoding="utf-8") as f:
    config = json.load(f)

# Supports either descriptive or short threshold keys.
if "threshold_0_1" in config and "threshold_1_2" in config:
    t1 = float(config["threshold_0_1"])
    t2 = float(config["threshold_1_2"])
elif "threshold_1" in config and "threshold_2" in config:
    t1 = float(config["threshold_1"])
    t2 = float(config["threshold_2"])
else:
    raise KeyError(
        "Unknown threshold JSON format. "
        f"Available keys: {list(config.keys())}"
    )

assert -1 <= t1 < t2 <= 1, "Invalid calibrated thresholds"

print("Threshold 1:", t1)
print("Threshold 2:", t2)

# --------------------------------------------------
# 5. GENERATE EMBEDDINGS
# --------------------------------------------------

print("\nGenerating problem embeddings...")

problem_embeddings = model.encode(
    test["problem_text"].astype(str).tolist(),
    convert_to_tensor=True,
    batch_size=16,
    show_progress_bar=True,
)

print("\nGenerating mechanism embeddings...")

mechanism_embeddings = model.encode(
    test["mechanism_text"].astype(str).tolist(),
    convert_to_tensor=True,
    batch_size=16,
    show_progress_bar=True,
)

# --------------------------------------------------
# 6. CALCULATE COSINE SIMILARITY
# --------------------------------------------------

similarity = torch.nn.functional.cosine_similarity(
    problem_embeddings,
    mechanism_embeddings,
).cpu().numpy()

true_labels = test["review_label"].to_numpy()

# --------------------------------------------------
# 7. APPLY CALIBRATED THRESHOLDS
# --------------------------------------------------

predicted = np.where(
    similarity < t1,
    0,
    np.where(similarity < t2, 1, 2)
)

# --------------------------------------------------
# 8. EVALUATE MODEL
# --------------------------------------------------

mae = mean_absolute_error(
    true_labels / 2.0,
    similarity
)

accuracy = accuracy_score(
    true_labels,
    predicted
)

print("\nSYNAPSE MODEL EVALUATION")
print("=" * 45)

print("Test samples:", len(test))
print("Similarity MAE:", round(mae, 4))
print("Calibrated classification accuracy:", round(accuracy, 4))

print("\nConfusion matrix:")
print(
    confusion_matrix(
        true_labels,
        predicted,
        labels=[0, 1, 2]
    )
)

print("\nClassification report:")
print(
    classification_report(
        true_labels,
        predicted,
        labels=[0, 1, 2],
        zero_division=0
    )
)

# --------------------------------------------------
# 9. SAVE TEST PREDICTIONS
# --------------------------------------------------

test["predicted_label"] = predicted
test["similarity_score"] = similarity

output = ROOT / "data" / "processed" / "test_predictions.csv"

test.to_csv(output, index=False)

print("\nPredictions saved:", output)
print("\nSYNAPSE EVALUATION COMPLETE")
