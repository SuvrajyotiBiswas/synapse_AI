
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
    classification_report,
    confusion_matrix,
)

# 1. PATHS
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
MODELS = ROOT / "models"

TEST_FILE = DATA / "test_pairs.csv"
OUTPUT_FILE = DATA / "relevance_test_predictions.csv"

# 2. DEVICE
device = "cuda" if torch.cuda.is_available() else "cpu"
print("Device:", device)

# 3. LOAD TEST DATA
test = pd.read_csv(TEST_FILE)

required = ["problem_text", "mechanism_text", "review_label"]
test = test.dropna(subset=required).copy()

test["review_label"] = pd.to_numeric(
    test["review_label"], errors="raise"
).astype(int)

assert test["review_label"].isin([0, 1, 2]).all()

print("Test samples:", len(test))

# 4. LOAD TRAINED MODELS
print("\nLoading SYNAPSE embedding model...")

model = SentenceTransformer(
    str(MODELS / "synapse_similarity_model"),
    device=device
)

print("Loading relevance classifier...")

classifier = joblib.load(
    MODELS / "relevance_classifier.joblib"
)

# 5. GENERATE EMBEDDINGS
def encode(texts):
    return model.encode(
        texts.astype(str).tolist(),
        batch_size=16,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

print("\nGenerating problem embeddings...")
p = encode(test["problem_text"])

print("\nGenerating mechanism embeddings...")
m = encode(test["mechanism_text"])

# 6. CONSTRUCT FEATURES
similarity = np.sum(p * m, axis=1)

features = np.hstack([
    np.abs(p - m),
    p * m,
    similarity.reshape(-1, 1)
]).astype(np.float32)

# 7. PREDICT
predictions = classifier.predict(features)
true_labels = test["review_label"].to_numpy()

# 8. EVALUATE
accuracy = accuracy_score(true_labels, predictions)

macro_f1 = f1_score(
    true_labels,
    predictions,
    average="macro",
    zero_division=0
)

print("\nSYNAPSE FINAL TEST EVALUATION")
print("=" * 45)

print("Test samples:", len(test))
print("Test accuracy:", round(accuracy, 4))
print("Test macro F1:", round(macro_f1, 4))

print("\nConfusion matrix:")
print(confusion_matrix(
    true_labels,
    predictions,
    labels=[0, 1, 2]
))

print("\nClassification report:")
print(classification_report(
    true_labels,
    predictions,
    labels=[0, 1, 2],
    zero_division=0
))

# 9. SAVE PREDICTIONS
test["predicted_label"] = predictions
test["similarity_score"] = similarity
test["correct_prediction"] = (
    true_labels == predictions
)

test.to_csv(OUTPUT_FILE, index=False)

print("\nPredictions saved:", OUTPUT_FILE)

# 10. SAVE METRICS
metrics = {
    "test_samples": len(test),
    "test_accuracy": float(accuracy),
    "test_macro_f1": float(macro_f1),
    "device": device,
}

metrics_file = MODELS / "relevance_test_metrics.json"

with open(metrics_file, "w", encoding="utf-8") as f:
    json.dump(metrics, f, indent=4)

print("Metrics saved:", metrics_file)
print("\nFINAL TEST EVALUATION COMPLETE")