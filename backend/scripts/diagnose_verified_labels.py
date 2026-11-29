
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

df = pd.read_csv(DATA / "test_pairs_verified.csv")
pred = pd.read_csv(DATA / "verified_test_predictions.csv")

print("\nSYNAPSE VERIFIED LABEL DIAGNOSTICS")
print("=" * 45)

print("Total records:", len(df))
print("\nCorrected label distribution:")
print(df["review_label"].value_counts().sort_index())

print("\nReview status:")
if "quality_review_status" in df.columns:
    print(df["quality_review_status"].value_counts(dropna=False))
else:
    print("No quality_review_status column")

print("\nMissing optional fields:")
for col in ["shared_principle", "proposed_transfer",
            "data_provenance"]:
    if col in df.columns:
        print(col, ":", df[col].isna().sum())

print("\nPrediction errors by actual class:")
errors = pred[pred["review_label"] != pred["predicted_label"]]
print(errors["review_label"].value_counts().sort_index())

print("\nTotal prediction errors:", len(errors))

print("\nDiagnostics complete")
