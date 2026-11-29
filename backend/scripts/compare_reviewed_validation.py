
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
# 1. PATHS
# -----------------------------------------

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
MODELS = ROOT / "models"

VALIDATION = DATA / "validation_pairs_fully_reviewed.csv"

CLASSIFIERS = {
    "Improved": "relevance_classifier_improved.joblib",
    "Targeted": "relevance_classifier_targeted.joblib"
}

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
print("Device:", DEVICE)

# -----------------------------------------
# 2. LOAD VALIDATION DATA
# -----------------------------------------

df = pd.read_csv(VALIDATION)

required = [
    "problem_text",
    "mechanism_text",
    "review_label",
    "label_verified"
]

if not set(required).issubset(df.columns):
    raise ValueError("Missing required validation columns")

if df[required].isna().any().any():
    raise ValueError("Validation contains missing values")

if not df["review_label"].isin([0, 1, 2]).all():
    raise ValueError("Invalid relevance labels")

verified = (
    df["label_verified"]
    .astype(str)
    .str.lower()
    .eq("true")
)

if not verified.all():
    raise ValueError("Some validation labels are not approved")

y = df["review_label"].astype(int).to_numpy()

print("Validation samples:", len(df))
print("\nLabel distribution:")
print(df["review_label"].value_counts().sort_index())

# -----------------------------------------
# 3. GENERATE EMBEDDING FEATURES
# -----------------------------------------

print("\nLoading SYNAPSE embedding model...")

model = SentenceTransformer(
    str(MODELS / "synapse_similarity_model"),
    device=DEVICE
)

print("Generating embeddings...")

p = model.encode(
    df["problem_text"].astype(str).tolist(),
    batch_size=16,
    normalize_embeddings=True,
    convert_to_numpy=True,
    show_progress_bar=True
)

m = model.encode(
    df["mechanism_text"].astype(str).tolist(),
    batch_size=16,
    normalize_embeddings=True,
    convert_to_numpy=True,
    show_progress_bar=True
)

X = np.hstack([
    np.abs(p - m),
    p * m,
    np.sum(p * m, axis=1, keepdims=True)
]).astype(np.float32)

# -----------------------------------------
# 4. COMPARE CLASSIFIERS
# -----------------------------------------

results = []
predictions_file = df.copy()

for name, filename in CLASSIFIERS.items():

    print("\n" + "=" * 50)
    print("MODEL:", name)
    print("=" * 50)

    classifier = joblib.load(MODELS / filename)
    predictions = classifier.predict(X)

    accuracy = accuracy_score(y, predictions)

    macro_f1 = f1_score(
        y,
        predictions,
        labels=[0, 1, 2],
        average="macro",
        zero_division=0
    )

    print("Accuracy:", round(accuracy, 4))
    print("Macro F1:", round(macro_f1, 4))

    print("\nConfusion matrix:")
    print(confusion_matrix(
        y,
        predictions,
        labels=[0, 1, 2]
    ))

    print("\nClassification report:")
    print(classification_report(
        y,
        predictions,
        labels=[0, 1, 2],
        zero_division=0
    ))

    results.append({
        "model": name,
        "accuracy": float(accuracy),
        "macro_f1": float(macro_f1)
    })

    predictions_file[
        f"{name.lower()}_prediction"
    ] = predictions

# -----------------------------------------
# 5. SAVE RESULTS
# -----------------------------------------

comparison = pd.DataFrame(results)

comparison.to_csv(
    DATA / "reviewed_validation_comparison.csv",
    index=False
)

predictions_file.to_csv(
    DATA / "reviewed_validation_predictions.csv",
    index=False
)

with open(
    MODELS / "reviewed_validation_metrics.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(results, f, indent=4)

print("\nFINAL COMPARISON")
print("=" * 50)
print(comparison.to_string(index=False))

print("\nResults saved successfully.")
print("STEP 9.11 COMPLETE")
