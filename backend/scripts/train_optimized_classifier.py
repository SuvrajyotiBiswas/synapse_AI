
from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd
import torch

from sentence_transformers import SentenceTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
MODELS = ROOT / "models"

TRAIN_FILE = DATA / "train_pairs_targeted_corrected.csv"
VAL_FILE = DATA / "validation_pairs_fully_reviewed.csv"

device = "cuda" if torch.cuda.is_available() else "cpu"
print("Device:", device)

train = pd.read_csv(TRAIN_FILE)
val = pd.read_csv(VAL_FILE)

required = ["problem_text", "mechanism_text", "review_label"]

for name, df in [("train", train), ("validation", val)]:
    if not set(required).issubset(df.columns):
        raise ValueError(f"{name}: missing required columns")
    if df[required].isna().any().any():
        raise ValueError(f"{name}: missing values")
    if not df["review_label"].isin([0, 1, 2]).all():
        raise ValueError(f"{name}: invalid labels")

if not val["label_verified"].astype(str).str.lower().eq("true").all():
    raise ValueError("Validation labels must all be reviewed")

print("Training samples:", len(train))
print("Validation samples:", len(val))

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

y_train = train["review_label"].astype(int).to_numpy()
y_val = val["review_label"].astype(int).to_numpy()

verified = (
    train["label_verified"]
    .astype(str)
    .str.lower()
    .eq("true")
    .to_numpy()
)

best_score = -1.0
best_accuracy = -1.0
best_model = None
best_config = None
results = []

print("\nComparing classifier configurations...")

for C in [0.01, 0.1, 1.0, 10.0]:
    for class_weight in [None, "balanced"]:
        for verified_weight in [1.0, 2.0, 3.0]:

            weights = np.where(
                verified, verified_weight, 1.0
            )

            clf = LogisticRegression(
                C=C,
                class_weight=class_weight,
                max_iter=3000,
                random_state=42
            )

            clf.fit(
                X_train,
                y_train,
                sample_weight=weights
            )

            predictions = clf.predict(X_val)

            accuracy = accuracy_score(y_val, predictions)
            macro_f1 = f1_score(
                y_val,
                predictions,
                average="macro",
                zero_division=0
            )

            config = {
                "C": C,
                "class_weight": class_weight,
                "verified_weight": verified_weight
            }

            results.append({
                **config,
                "validation_accuracy": float(accuracy),
                "validation_macro_f1": float(macro_f1)
            })

            if (
                macro_f1 > best_score
                or (
                    macro_f1 == best_score
                    and accuracy > best_accuracy
                )
            ):
                best_score = macro_f1
                best_accuracy = accuracy
                best_model = clf
                best_config = config

results_df = pd.DataFrame(results).sort_values(
    ["validation_macro_f1", "validation_accuracy"],
    ascending=False
)

print("\nTOP 10 CONFIGURATIONS")
print("=" * 65)
print(results_df.head(10).to_string(index=False))

print("\nBEST CONFIGURATION")
print(best_config)
print("Validation accuracy:", round(best_accuracy, 4))
print("Validation Macro F1:", round(best_score, 4))

model_path = MODELS / "relevance_classifier_optimized.joblib"
joblib.dump(best_model, model_path)

metadata = {
    "training_file": TRAIN_FILE.name,
    "validation_file": VAL_FILE.name,
    "model_type": "LogisticRegression",
    "embedding_model": "synapse_similarity_model",
    "feature_type": "absolute_difference_product_cosine",
    "best_configuration": best_config,
    "validation_accuracy": float(best_accuracy),
    "validation_macro_f1": float(best_score),
    "test_evaluated": False
}

with open(
    MODELS / "optimized_classifier_metadata.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(metadata, f, indent=4)

results_df.to_csv(
    DATA / "optimized_classifier_comparison.csv",
    index=False
)

print("\nOptimized model saved:", model_path)
print("Configuration comparison saved.")
print("TEST DATA NOT USED")
print("\nOPTIMIZATION COMPLETE")
