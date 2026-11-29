
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from sentence_transformers import SentenceTransformer
from sklearn.metrics import mean_absolute_error, roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
FINETUNED = ROOT / "models" / "synapse_similarity_model"
BASE = "sentence-transformers/all-MiniLM-L6-v2"

device = "cuda" if torch.cuda.is_available() else "cpu"

validation = pd.read_csv(DATA / "validation_pairs.csv")
test = pd.read_csv(DATA / "test_pairs.csv")

required = ["problem_text", "mechanism_text", "review_label"]

for name, df in [("validation", validation), ("test", test)]:
    if df[required].isna().any().any():
        raise ValueError(f"Missing values in {name}")
    if not df["review_label"].isin([0, 1, 2]).all():
        raise ValueError(f"Invalid labels in {name}")

def scores_for(model, df):
    a = model.encode(
        df["problem_text"].astype(str).tolist(),
        batch_size=16,
        normalize_embeddings=True,
        show_progress_bar=False
    )
    b = model.encode(
        df["mechanism_text"].astype(str).tolist(),
        batch_size=16,
        normalize_embeddings=True,
        show_progress_bar=False
    )
    return np.sum(a * b, axis=1)

def report(name, model):
    print(f"\n{name}")
    print("-" * 45)

    val_scores = scores_for(model, validation)
    test_scores = scores_for(model, test)

    y_val = validation["review_label"].to_numpy()
    y_test = test["review_label"].to_numpy()

    # Select thresholds using validation only.
    best_accuracy = -1
    best_thresholds = None

    for low in np.linspace(-0.2, 0.8, 51):
        for high in np.linspace(low + 0.02, 1.0, 51):
            pred = np.where(
                val_scores < low, 0,
                np.where(val_scores < high, 1, 2)
            )
            accuracy = np.mean(pred == y_val)

            if accuracy > best_accuracy:
                best_accuracy = accuracy
                best_thresholds = (low, high)

    low, high = best_thresholds
    test_pred = np.where(
        test_scores < low, 0,
        np.where(test_scores < high, 1, 2)
    )

    print("Validation accuracy:", round(best_accuracy, 4))
    print("Test accuracy:", round(np.mean(test_pred == y_test), 4))
    print("Test similarity MAE:", round(
        mean_absolute_error(y_test / 2.0, test_scores), 4
    ))

    # AUC: can the model rank strongly relevant pairs
    # above other pairs?
    binary = (y_test == 2).astype(int)

    if len(np.unique(binary)) == 2:
        print("Test ROC-AUC:", round(
            roc_auc_score(binary, test_scores), 4
        ))

    print("Thresholds:", round(low, 3), round(high, 3))

print("Device:", device)
print("Validation examples:", len(validation))
print("Test examples:", len(test))

base_model = SentenceTransformer(BASE, device=device)
report("ORIGINAL MINILM", base_model)

del base_model
if device == "cuda":
    torch.cuda.empty_cache()

trained_model = SentenceTransformer(str(FINETUNED), device=device)
report("FINE-TUNED SYNAPSE", trained_model)
