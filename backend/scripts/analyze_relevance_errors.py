
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

df = pd.read_csv(DATA / "relevance_test_predictions.csv")

errors = df[
    df["review_label"] != df["predicted_label"]
].copy()

print("\nSYNAPSE CLASSIFICATION ERROR ANALYSIS")
print("=" * 60)
print("Total errors:", len(errors))

for i, (_, row) in enumerate(errors.iterrows(), start=1):
    print(f"\n{'=' * 60}")
    print(f"ERROR {i}")
    print(f"Problem ID: {row['problem_id']}")
    print(f"Mechanism ID: {row['mechanism_id']}")
    print(f"Actual label: {row['review_label']}")
    print(f"Predicted label: {row['predicted_label']}")
    print(f"Similarity: {row['similarity_score']:.4f}")

    print("\nPROBLEM:")
    print(row["problem_text"])

    print("\nSCIENTIFIC MECHANISM:")
    print(row["mechanism_text"])

    print("\nSHARED PRINCIPLE:")
    print(row.get("shared_principle", "N/A"))

    print("\nPROPOSED TRANSFER:")
    print(row.get("proposed_transfer", "N/A"))

    print("\nDATA PROVENANCE:")
    print(row.get("data_provenance", "N/A"))

output = DATA / "relevance_classification_errors.csv"
errors.to_csv(output, index=False)

print("\nErrors saved:", output)
