
from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd
import torch

from sentence_transformers import SentenceTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, classification_report

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
MODELS = ROOT / "models"

device = "cuda" if torch.cuda.is_available() else "cpu"
print("Device:", device)

train = pd.read_csv(DATA / "train_pairs_corrected.csv")
val = pd.read_csv(DATA / "validation_pairs_corrected.csv")

model = SentenceTransformer(
    str(MODELS / "synapse_similarity_model"),
    device=device
)

def make_features(df):
    p = model.encode(
        df["problem_text"].astype(str).tolist(),
        batch_size=16,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    m = model.encode(
        df["mechanism_text"].astype(str).tolist(),
        batch_size=16,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    similarity = np.sum(p * m, axis=1)

    return np.hstack([
        np.abs(p - m),
        p * m,
        similarity.reshape(-1, 1)
    ]).astype(np.float32)

print("\nGenerating training features...")
X_train = make_features(train)

print("\nGenerating validation features...")
X_val = make_features(val)

y_train = train["review_label"].astype(int)
y_val = val["review_label"].astype(int)

verified = (
    train["label_verified"]
    .astype(str)
    .str.lower()
    .eq("true")
)

weights = np.where(verified, 3.0, 1.0)

classifier = LogisticRegression(
    max_iter=3000,
    class_weight="balanced",
    random_state=42
)

print("\nTraining corrected classifier...")
classifier.fit(
    X_train,
    y_train,
    sample_weight=weights
)

predictions = classifier.predict(X_val)

accuracy = accuracy_score(y_val, predictions)
macro_f1 = f1_score(
    y_val,
    predictions,
    average="macro",
    zero_division=0
)

print("\nSYNAPSE RETRAINED CLASSIFIER")
print("=" * 40)
print("Validation accuracy:", round(accuracy, 4))
print("Validation macro F1:", round(macro_f1, 4))

print("\nClassification report:")
print(classification_report(
    y_val,
    predictions,
    labels=[0, 1, 2],
    zero_division=0
))

output = MODELS / "relevance_classifier_retrained.joblib"
joblib.dump(classifier, output)

metadata = {
    "model_type": "LogisticRegression",
    "embedding_model": "synapse_similarity_model",
    "feature_type": "absolute_difference_product_cosine",
    "validation_accuracy": float(accuracy),
    "validation_macro_f1": float(macro_f1),
    "verified_sample_weight": 3.0,
    "unverified_sample_weight": 1.0
}

with open(
    MODELS / "relevance_classifier_retrained_metadata.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(metadata, f, indent=4)

print("\nModel saved:", output)
print("RETRAINING COMPLETE")
