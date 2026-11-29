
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

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
MODELS = ROOT / "models"

device = "cuda" if torch.cuda.is_available() else "cpu"

print("Device:", device)

# Load corrected evaluation data
df = pd.read_csv(DATA / "test_pairs_verified.csv")

required = ["problem_text", "mechanism_text", "review_label"]
assert df[required].notna().all().all()

y = df["review_label"].astype(int).to_numpy()
assert np.isin(y, [0, 1, 2]).all()

# Load existing trained models
print("Loading SYNAPSE embedding model...")
model = SentenceTransformer(
    str(MODELS / "synapse_similarity_model"),
    device=device
)

print("Loading relevance classifier...")
classifier = joblib.load(
    MODELS / "relevance_classifier.joblib"
)

# Generate embeddings
def encode(column):
    return model.encode(
        df[column].astype(str).tolist(),
        batch_size=16,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

print("Generating embeddings...")
p = encode("problem_text")
m = encode("mechanism_text")

similarity = np.sum(p * m, axis=1)

# Match the features used during training
features = np.hstack([
    np.abs(p - m),
    p * m,
    similarity.reshape(-1, 1)
]).astype(np.float32)

# Predict using the existing classifier
predictions = classifier.predict(features)

accuracy = accuracy_score(y, predictions)
macro_f1 = f1_score(
    y, predictions, average="macro", zero_division=0
)

print("\nSYNAPSE VERIFIED DATASET EVALUATION")
print("=" * 45)
print("Test samples:", len(df))
print("Accuracy:", round(accuracy, 4))
print("Macro F1:", round(macro_f1, 4))

print("\nConfusion matrix:")
print(confusion_matrix(y, predictions, labels=[0, 1, 2]))

print("\nClassification report:")
print(classification_report(
    y, predictions, labels=[0, 1, 2],
    zero_division=0
))

# Save predictions
df["predicted_label"] = predictions
df["similarity_score"] = similarity

output = DATA / "verified_test_predictions.csv"
df.to_csv(output, index=False)

# Save metrics
metrics = {
    "test_samples": len(df),
    "accuracy": float(accuracy),
    "macro_f1": float(macro_f1),
    "note": "45 reviewed labels; 45 original labels retained"
}

metrics_path = MODELS / "verified_test_metrics.json"

with open(metrics_path, "w", encoding="utf-8") as f:
    json.dump(metrics, f, indent=4)

print("\nPredictions saved:", output)
print("Metrics saved:", metrics_path)
print("\nVERIFIED EVALUATION COMPLETE")
