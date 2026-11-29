
from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd
import torch

from sentence_transformers import SentenceTransformer
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    confusion_matrix,
    classification_report
)

# -----------------------------------------
# 1. PATHS AND DEVICE
# -----------------------------------------

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
MODELS = ROOT / "models"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
print("Device:", DEVICE)

# -----------------------------------------
# 2. LOAD TEST DATA
# -----------------------------------------

test = pd.read_csv(DATA / "test_pairs_verified.csv")

required = [
    "problem_text",
    "mechanism_text",
    "review_label"
]

missing_columns = set(required) - set(test.columns)

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

if test[required].isna().any().any():
    raise ValueError(
        "Missing problem text, mechanism text, or review labels"
    )

# Corrected review_label values are already
# stored in test_pairs_verified.csv.
# Some records have not been manually verified.

test["evaluation_label"] = pd.to_numeric(
    test["review_label"],
    errors="raise"
).astype(int)

if not test["evaluation_label"].isin([0, 1, 2]).all():
    raise ValueError("Invalid evaluation labels")

print("Evaluation labels prepared successfully")
print("Test samples:", len(test))

print("\nTest label distribution:")
print(
    test["evaluation_label"]
    .value_counts()
    .sort_index()
)

# -----------------------------------------
# 3. LOAD MODELS
# -----------------------------------------

print("\nLoading SYNAPSE embedding model...")

model = SentenceTransformer(
    str(MODELS / "synapse_similarity_model"),
    device=DEVICE
)

print("Loading improved classifier...")

classifier = joblib.load(
    MODELS / "relevance_classifier_improved.joblib"
)

# -----------------------------------------
# 4. GENERATE EMBEDDINGS
# -----------------------------------------

print("\nGenerating embeddings...")

p = model.encode(
    test["problem_text"].astype(str).tolist(),
    batch_size=16,
    normalize_embeddings=True,
    convert_to_numpy=True,
    show_progress_bar=True
)

m = model.encode(
    test["mechanism_text"].astype(str).tolist(),
    batch_size=16,
    normalize_embeddings=True,
    convert_to_numpy=True,
    show_progress_bar=True
)

# -----------------------------------------
# 5. GENERATE CLASSIFIER FEATURES
# -----------------------------------------

X_test = np.hstack([
    np.abs(p - m),
    p * m,
    np.sum(p * m, axis=1, keepdims=True)
]).astype(np.float32)

y_test = test["evaluation_label"].to_numpy()

# -----------------------------------------
# 6. MAKE PREDICTIONS
# -----------------------------------------

print("\nEvaluating improved classifier...")

predictions = classifier.predict(X_test)

# -----------------------------------------
# 7. CALCULATE METRICS
# -----------------------------------------

accuracy = accuracy_score(
    y_test,
    predictions
)

macro_f1 = f1_score(
    y_test,
    predictions,
    average="macro",
    zero_division=0
)

print("\nIMPROVED CLASSIFIER TEST RESULTS")
print("=" * 50)

print("Accuracy:", round(accuracy, 4))
print("Macro F1:", round(macro_f1, 4))

print("\nConfusion matrix:")
print(
    confusion_matrix(
        y_test,
        predictions,
        labels=[0, 1, 2]
    )
)

print("\nClassification report:")
print(
    classification_report(
        y_test,
        predictions,
        labels=[0, 1, 2],
        zero_division=0
    )
)

# -----------------------------------------
# 8. SAVE PREDICTIONS
# -----------------------------------------

test["predicted_label"] = predictions

predictions_path = (
    DATA / "improved_test_predictions.csv"
)

test.to_csv(
    predictions_path,
    index=False
)

# -----------------------------------------
# 9. SAVE METRICS
# -----------------------------------------

metrics = {
    "model": "relevance_classifier_improved",
    "accuracy": float(accuracy),
    "macro_f1": float(macro_f1),
    "test_samples": int(len(test)),
    "label_source": "corrected_review_label",
    "evaluation_note": (
        "Some test labels have not been manually verified."
    )
}

metrics_path = (
    MODELS / "improved_test_metrics.json"
)

with open(
    metrics_path,
    "w",
    encoding="utf-8"
) as f:
    json.dump(metrics, f, indent=4)

# -----------------------------------------
# 10. FINISH
# -----------------------------------------

print("\nPredictions saved:", predictions_path)
print("Metrics saved:", metrics_path)

print("\nEVALUATION COMPLETE")
