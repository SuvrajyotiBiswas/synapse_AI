
from pathlib import Path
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

df = pd.read_csv(DATA / "test_pairs_verified.csv")

required = ["problem_text", "mechanism_text", "review_label"]

if df[required].isna().any().any():
    raise ValueError("Test data contains missing values")

if not df["review_label"].isin([0, 1, 2]).all():
    raise ValueError("Invalid test labels")

print("Test samples:", len(df))

model = SentenceTransformer(
    str(MODELS / "synapse_similarity_model"),
    device=device
)

def encode(column):
    return model.encode(
        df[column].astype(str).tolist(),
        batch_size=16,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    )

print("\nGenerating embeddings...")
p = encode("problem_text")
m = encode("mechanism_text")

similarity = np.sum(p * m, axis=1)

X_test = np.hstack([
    np.abs(p - m),
    p * m,
    similarity.reshape(-1, 1)
]).astype(np.float32)

y_test = df["review_label"].astype(int).to_numpy()

models = {
    "Original": "relevance_classifier.joblib",
    "Retrained": "relevance_classifier_retrained.joblib",
    "Optimized": "relevance_classifier_optimized.joblib"
}

results = []

for name, filename in models.items():
    print("\n" + "=" * 50)
    print("MODEL:", name)

    classifier = joblib.load(MODELS / filename)
    predictions = classifier.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)
    macro_f1 = f1_score(
        y_test,
        predictions,
        average="macro",
        zero_division=0
    )

    print("Accuracy:", round(accuracy, 4))
    print("Macro F1:", round(macro_f1, 4))

    print("\nConfusion matrix:")
    print(confusion_matrix(
        y_test,
        predictions,
        labels=[0, 1, 2]
    ))

    print("\nClassification report:")
    print(classification_report(
        y_test,
        predictions,
        labels=[0, 1, 2],
        zero_division=0
    ))

    results.append({
        "model": name,
        "accuracy": float(accuracy),
        "macro_f1": float(macro_f1)
    })

print("\nFINAL MODEL COMPARISON")
print("=" * 50)

comparison = pd.DataFrame(results)
print(comparison.to_string(index=False))

output = DATA / "final_classifier_comparison.csv"
comparison.to_csv(output, index=False)

print("\nResults saved:", output)
print("FINAL EVALUATION COMPLETE")
