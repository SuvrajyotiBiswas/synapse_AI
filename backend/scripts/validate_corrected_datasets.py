
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

for name in ["train", "validation"]:
    original = pd.read_csv(DATA / f"{name}_pairs.csv")
    corrected = pd.read_csv(DATA / f"{name}_pairs_corrected.csv")

    print(f"\n{name.upper()} DATASET")
    print("=" * 40)

    assert len(original) == len(corrected), "Record count mismatch"
    assert corrected["review_label"].isin([0, 1, 2]).all()
    assert corrected["label_verified"].notna().all()

    reviewed = corrected["label_verified"].astype(str).str.lower().eq("true")

    changed = (
        original["review_label"].to_numpy()
        != corrected["review_label"].to_numpy()
    )

    assert not (changed & ~reviewed.to_numpy()).any(), \
        "Unreviewed labels were modified"

    print("Total records:", len(corrected))
    print("Reviewed records:", reviewed.sum())
    print("Labels changed:", changed.sum())

    print("\nLabel distribution:")
    print(corrected["review_label"].value_counts().sort_index())

    print("\nMissing required text:")
    print(corrected[["problem_text", "mechanism_text"]].isna().sum())

    print("\nVALIDATION PASSED")

print("\nALL DATASETS VALIDATED")
