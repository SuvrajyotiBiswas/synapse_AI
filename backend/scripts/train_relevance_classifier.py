
from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd
import torch

from sentence_transformers import SentenceTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix,
)
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

# -----------------------------------------
# 1. PATHS
# -----------------------------------------

ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "data" / "processed"
MODEL_DIR = ROOT / "models"
EMBEDDING_MODEL = MODEL_DIR / "synapse_similarity_model"

TRAIN = DATA / "train_pairs.csv"
VALIDATION = DATA / "validation_pairs.csv"

OUTPUT = MODEL_DIR / "relevance_classifier.joblib"

device = "cuda" if torch.cuda.is_available() else "cpu"

print("Device:", device)
print("Loading SYNAPSE embedding model...")

model = SentenceTransformer(
    str(EMBEDDING_MODEL),
    device=device
)

# -----------------------------------------
# 2. LOAD DATA
# -----------------------------------------

def load_data(path):
    df = pd.read_csv(path)

    required = [
        "problem_text",
        "mechanism_text",
        "review_label"
    ]

    df = df.dropna(subset=required).copy()

    df["review_label"] = pd.to_numeric(
        df["review_label"],
        errors="raise"
    ).astype(int)

    assert df["review_label"].isin([0, 1, 2]).all()

    return df


train = load_data(TRAIN)
validation = load_data(VALIDATION)

print("Training samples:", len(train))
print("Validation samples:", len(validation))

# -----------------------------------------
# 3. GENERATE EMBEDDING FEATURES
# -----------------------------------------

def generate_features(df):
    problems = model.encode(
        df["problem_text"].astype(str).tolist(),
        batch_size=16,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True,
    )

    mechanisms = model.encode(
        df["mechanism_text"].astype(str).tolist(),
        batch_size=16,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True,
    )

    difference = np.abs(problems - mechanisms)
    product = problems * mechanisms

    cosine = np.sum(
        problems * mechanisms,
        axis=1,
        keepdims=True
    )

    return np.hstack([
        difference,
        product,
        cosine
    ]).astype(np.float32)


print("\nGenerating training features...")
X_train = generate_features(train)

print("\nGenerating validation features...")
X_val = generate_features(validation)

y_train = train["review_label"].to_numpy()
y_val = validation["review_label"].to_numpy()

# -----------------------------------------
# 4. TRAIN CLASSIFIER
# -----------------------------------------

print("\nTraining relevance classifier...")

classifier = make_pipeline(
    StandardScaler(),
    LogisticRegression(
        max_iter=3000,
        class_weight="balanced",
        random_state=42
    )
)

classifier.fit(X_train, y_train)

# -----------------------------------------
# 5. VALIDATION
# -----------------------------------------

predictions = classifier.predict(X_val)

accuracy = accuracy_score(y_val, predictions)
macro_f1 = f1_score(
    y_val,
    predictions,
    average="macro",
    zero_division=0
)

print("\nSYNAPSE CLASSIFIER RESULTS")
print("=" * 45)

print("Validation accuracy:", round(accuracy, 4))
print("Validation macro F1:", round(macro_f1, 4))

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

# -----------------------------------------
# 6. SAVE CLASSIFIER
# -----------------------------------------

joblib.dump(classifier, OUTPUT)

metadata = {
    "model_type": "LogisticRegression",
    "embedding_model": "synapse_similarity_model",
    "feature_type": "absolute_difference_product_cosine",
    "validation_accuracy": float(accuracy),
    "validation_macro_f1": float(macro_f1),
    "classes": [0, 1, 2]
}

metadata_path = MODEL_DIR / "relevance_classifier_metadata.json"

with open(metadata_path, "w", encoding="utf-8") as f:
    json.dump(metadata, f, indent=4)

print("\nClassifier saved:", OUTPUT)
print("Metadata saved:", metadata_path)
print("\nTRAINING COMPLETE")
