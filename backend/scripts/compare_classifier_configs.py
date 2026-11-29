
from pathlib import Path
import numpy as np
import pandas as pd
import torch

from sentence_transformers import SentenceTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    confusion_matrix
)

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

def features(df):
    p = model.encode(
        df["problem_text"].astype(str).tolist(),
        batch_size=16,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False
    )

    m = model.encode(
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

print("\nGenerating embeddings...")
X_train = features(train)
X_val = features(val)

y_train = train["review_label"].astype(int)
y_val = val["review_label"].astype(int)

verified = (
    train["label_verified"]
    .astype(str)
    .str.lower()
    .eq("true")
    .to_numpy()
)

results = []

for scaling in [False, True]:
    for balancing in [False, True]:
        for verified_weight in [1.0, 3.0]:

            lr = LogisticRegression(
                max_iter=3000,
                class_weight="balanced" if balancing else None,
                random_state=42
            )

            if scaling:
                classifier = make_pipeline(
                    StandardScaler(),
                    lr
                )
            else:
                classifier = lr

            weights = np.where(
                verified,
                verified_weight,
                1.0
            )

            if scaling:
                classifier.fit(
                    X_train,
                    y_train,
                    logisticregression__sample_weight=weights
                )
            else:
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

            results.append({
                "scaling": scaling,
                "balanced": balancing,
                "verified_weight": verified_weight,
                "accuracy": accuracy,
                "macro_f1": macro_f1,
                "predicted_class_0": int((predictions == 0).sum()),
                "predicted_class_1": int((predictions == 1).sum()),
                "predicted_class_2": int((predictions == 2).sum())
            })

results = pd.DataFrame(results)
results = results.sort_values(
    ["macro_f1", "accuracy"],
    ascending=False
)

print("\nCLASSIFIER COMPARISON")
print("=" * 90)
print(results.to_string(index=False))

best = results.iloc[0]

print("\nBEST VALIDATION CONFIGURATION")
print("=" * 45)
print(best.to_string())

output = DATA / "classifier_config_comparison.csv"
results.to_csv(output, index=False)

print("\nResults saved:", output)
print("COMPARISON COMPLETE")
