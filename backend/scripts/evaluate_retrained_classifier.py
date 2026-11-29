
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
    confusion_matrix
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
MODELS = ROOT / "models"

device = "cuda" if torch.cuda.is_available() else "cpu"
print("Device:", device)

# Load corrected test dataset
df = pd.read_csv(DATA / "test_pairs_verified.csv")

print("Test samples:", len(df))

assert df["review_label"].isin([0, 1, 2]).all()

# Load embedding model
print("\nLoading SYNAPSE embedding model...")

model = SentenceTransformer(
    str(MODELS / "synapse_similarity_model"),
    device=device
)

# Generate embeddings
def encode(texts):
    return model.encode(
        texts.astype(str).tolist(),
        batch_size=16,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    )

print("\nGenerating problem embeddings...")
p = encode(df["problem_text"])

print("\nGenerating mechanism embeddings...")
m = encode(df["mechanism_text"])

similarity = np.sum(p * m, axis=1)

features = np.hstack([
    np.abs(p - m),
    p * m,
    similarity.reshape(-1, 1)
]).astype(np.float32)

# Load retrained classifier
print("\nLoading retrained classifier...")

classifier = joblib.load(
    MODELS / "relevance_classifier_retrained.joblib"
)

# Predict
predictions = classifier.predict(features)
actual = df["review_label"].astype(int)

accuracy = accuracy_score(actual, predictions)
macro_f1 = f1_score(
    actual,
    predictions,
    average="macro",
    zero_division=0
)

print("\nSYNAPSE RETRAINED MODEL TEST EVALUATION")
print("=" * 45)

print("Test samples:", len(df))
print("Test accuracy:", round(accuracy, 4))
print("Test macro F1:", round(macro_f1, 4))

print("\nConfusion matrix:")
print(confusion_matrix(
    actual,
    predictions,
    labels=[0, 1, 2]
))

print("\nClassification report:")
print(classification_report(
    actual,
    predictions,
    labels=[0, 1, 2],
    zero_division=0
))

# Compare with original model
original_accuracy = 0.5444

print("\nMODEL COMPARISON")
print("=" * 45)

print("Original model accuracy:", original_accuracy)
print("Retrained model accuracy:", round(accuracy, 4))
print(
    "Accuracy difference (percentage points):",
    round((accuracy - original_accuracy) * 100, 2)
)

# Save predictions
result = df.copy()
result["predicted_label"] = predictions
result["similarity_score"] = similarity

output = DATA / "retrained_test_predictions.csv"
result.to_csv(output, index=False)

# Save metrics
metrics = {
    "test_samples": int(len(df)),
    "test_accuracy": float(accuracy),
    "test_macro_f1": float(macro_f1),
    "original_test_accuracy_reference": original_accuracy
}

with open(
    MODELS / "retrained_test_metrics.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(metrics, f, indent=4)

print("\nPredictions saved:", output)
print("Metrics saved successfully")
print("\nFINAL TEST EVALUATION COMPLETE")
