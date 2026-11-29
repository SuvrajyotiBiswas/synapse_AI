
from pathlib import Path
import joblib
import json
import numpy as np
import pandas as pd
import torch

from sentence_transformers import SentenceTransformer
from sklearn.metrics import accuracy_score, f1_score, classification_report, confusion_matrix

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
MODELS = ROOT / "models"

device = "cuda" if torch.cuda.is_available() else "cpu"

print("Device:", device)

# Load validation data
df = pd.read_csv(DATA / "validation_pairs.csv")
df = df.dropna(subset=["problem_text", "mechanism_text", "review_label"]).copy()
df["review_label"] = pd.to_numeric(df["review_label"], errors="raise").astype(int)
assert df["review_label"].isin([0, 1, 2]).all()

y = df["review_label"].to_numpy()

# Load embedding model
print("Loading SYNAPSE embedding model...")
model = SentenceTransformer(
    str(MODELS / "synapse_similarity_model"),
    device=device
)

# Generate normalized embeddings
def encode(texts):
    return model.encode(
        texts.astype(str).tolist(),
        batch_size=16,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

print("Generating embeddings...")
p = encode(df["problem_text"])
m = encode(df["mechanism_text"])

similarity = np.sum(p * m, axis=1)

# Model 1: calibrated similarity thresholds
with open(MODELS / "calibrated_thresholds.json", encoding="utf-8") as f:
    config = json.load(f)

print("Threshold config:", config)

# Use the same thresholds obtained from calibration
t1 = 0.58
t2 = 0.66

baseline_predictions = np.where(
    similarity < t1, 0,
    np.where(similarity < t2, 1, 2)
)

# Model 2: trained relevance classifier
classifier = joblib.load(
    MODELS / "relevance_classifier.joblib"
)

features = np.hstack([
    np.abs(p - m),
    p * m,
    similarity.reshape(-1, 1)
]).astype(np.float32)

classifier_predictions = classifier.predict(features)

# Compare results
def evaluate(name, predictions):
    acc = accuracy_score(y, predictions)
    f1 = f1_score(y, predictions, average="macro", zero_division=0)

    print(f"\n{name}")
    print("=" * 45)
    print("Accuracy:", round(acc, 4))
    print("Macro F1:", round(f1, 4))
    print("Confusion matrix:")
    print(confusion_matrix(y, predictions, labels=[0, 1, 2]))
    print(classification_report(y, predictions, labels=[0, 1, 2], zero_division=0))

    return {"model": name, "accuracy": acc, "macro_f1": f1}

results = [
    evaluate("Calibrated Threshold Model", baseline_predictions),
    evaluate("Trained Relevance Classifier", classifier_predictions)
]

summary = pd.DataFrame(results).sort_values(
    "macro_f1", ascending=False
)

print("\nMODEL COMPARISON")
print(summary.to_string(index=False))

output = DATA / "relevance_model_comparison.csv"
summary.to_csv(output, index=False)

print("\nSaved:", output)
