
from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd
import torch

from sentence_transformers import SentenceTransformer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    confusion_matrix,
    classification_report
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
MODELS = ROOT / "models"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
print("Device:", DEVICE)

train = pd.read_csv(
    DATA / "train_pairs_targeted_corrected.csv"
)

val = pd.read_csv(
    DATA / "validation_pairs_corrected.csv"
)

required = [
    "problem_text",
    "mechanism_text",
    "review_label"
]

for name, df in [("Training", train), ("Validation", val)]:
    if df[required].isna().any().any():
        raise ValueError(f"{name} contains missing values")

    if not df["review_label"].isin([0, 1, 2]).all():
        raise ValueError(f"{name} contains invalid labels")

print("Training examples:", len(train))
print("Validation examples:", len(val))

print("\nLoading embedding model...")

embedding_model = SentenceTransformer(
    str(MODELS / "synapse_similarity_model"),
    device=DEVICE
)

def make_features(df):
    p = embedding_model.encode(
        df["problem_text"].astype(str).tolist(),
        batch_size=16,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False
    )

    m = embedding_model.encode(
        df["mechanism_text"].astype(str).tolist(),
        batch_size=16,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False
    )

    return np.hstack([
        np.abs(p - m),
        p * m,
        np.sum(p * m, axis=1, keepdims=True)
    ]).astype(np.float32)

print("\nGenerating training features...")
X_train = make_features(train)

print("Generating validation features...")
X_val = make_features(val)

y_train = train["review_label"].astype(int)
y_val = val["review_label"].astype(int)

classifier = make_pipeline(
    StandardScaler(),
    LogisticRegression(
        max_iter=3000,
        class_weight="balanced",
        random_state=42
    )
)

print("\nTraining targeted classifier...")
classifier.fit(X_train, y_train)

predictions = classifier.predict(X_val)

accuracy = accuracy_score(y_val, predictions)
macro_f1 = f1_score(
    y_val,
    predictions,
    average="macro",
    zero_division=0
)

print("\nTARGETED CLASSIFIER VALIDATION")
print("=" * 50)

print("Accuracy:", round(accuracy, 4))
print("Macro F1:", round(macro_f1, 4))

print("\nConfusion matrix:")
print(confusion_matrix(
    y_val,
    predictions,
    labels=[0, 1, 2]
))

print("\nClassification report:")
print(classification_report(
    y_val,
    predictions,
    labels=[0, 1, 2],
    zero_division=0
))

output = MODELS / "relevance_classifier_targeted.joblib"
joblib.dump(classifier, output)

metadata = {
    "model_type": "StandardScaler + LogisticRegression",
    "training_data": "train_pairs_targeted_corrected.csv",
    "validation_data": "validation_pairs_corrected.csv",
    "training_examples": int(len(train)),
    "validation_examples": int(len(val)),
    "validation_accuracy": float(accuracy),
    "validation_macro_f1": float(macro_f1),
    "class_weight": "balanced"
}

with open(
    MODELS / "relevance_classifier_targeted_metadata.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(metadata, f, indent=4)

print("\nModel saved:", output)
print("TARGETED TRAINING COMPLETE")
