
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import torch

from sentence_transformers import SentenceTransformer
from sklearn.metrics import accuracy_score, f1_score

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
MODELS = ROOT / "models"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

val = pd.read_csv(
    DATA / "validation_pairs_corrected.csv"
)

model = SentenceTransformer(
    str(MODELS / "synapse_similarity_model"),
    device=DEVICE
)

p = model.encode(
    val["problem_text"].astype(str).tolist(),
    normalize_embeddings=True,
    convert_to_numpy=True
)

m = model.encode(
    val["mechanism_text"].astype(str).tolist(),
    normalize_embeddings=True,
    convert_to_numpy=True
)

X = np.hstack([
    np.abs(p - m),
    p * m,
    np.sum(p * m, axis=1, keepdims=True)
]).astype(np.float32)

y = val["review_label"].astype(int).to_numpy()

verified = (
    val["label_verified"]
    .astype(str)
    .str.lower()
    .eq("true")
    .to_numpy()
)

models = {
    "Improved": "relevance_classifier_improved.joblib",
    "Targeted": "relevance_classifier_targeted.joblib"
}

for name, filename in models.items():
    classifier = joblib.load(MODELS / filename)
    pred = classifier.predict(X)

    print("\nMODEL:", name)

    for group, mask in [
        ("Verified", verified),
        ("Unverified", ~verified)
    ]:
        if not mask.any():
            continue

        print(
            group,
            "| Samples:", int(mask.sum()),
            "| Accuracy:",
            round(accuracy_score(y[mask], pred[mask]), 4),
            "| Macro F1:",
            round(
                f1_score(
                    y[mask],
                    pred[mask],
                    labels=[0, 1, 2],
                    average="macro",
                    zero_division=0
                ),
                4
            )
        )

print("\nVALIDATION QUALITY ANALYSIS COMPLETE")
