
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

INPUT = DATA / "reviewed_validation_predictions.csv"
OUTPUT = DATA / "targeted_error_analysis.csv"

df = pd.read_csv(INPUT)

required = [
    "review_label",
    "targeted_prediction",
    "problem_text",
    "mechanism_text"
]

missing = set(required) - set(df.columns)
if missing:
    raise ValueError(f"Missing columns: {missing}")

df["correct_prediction"] = (
    df["review_label"] == df["targeted_prediction"]
)

errors = df.loc[~df["correct_prediction"]].copy()

errors["error_type"] = "Other classification error"

false_strong = (
    (errors["targeted_prediction"] == 2)
    & (errors["review_label"] != 2)
)

errors.loc[
    false_strong, "error_type"
] = "False strong relevance"

missed_strong = (
    (errors["review_label"] == 2)
    & (errors["targeted_prediction"] != 2)
)

errors.loc[
    missed_strong, "error_type"
] = "Missed strong relevance"

errors.to_csv(OUTPUT, index=False)

print("\nSYNAPSE TARGETED ERROR ANALYSIS")
print("=" * 50)

print("Total validation records:", len(df))
print("Correct predictions:", int(df["correct_prediction"].sum()))
print("Incorrect predictions:", len(errors))

print("\nError distribution:")
print(errors["error_type"].value_counts())

print("\nFalse strong-relevance examples:")

examples = errors[
    errors["error_type"] == "False strong relevance"
]

for i, row in enumerate(examples.head(5).itertuples(), 1):
    print(f"\nExample {i}")
    print("Problem:", str(row.problem_text)[:200])
    print("Mechanism:", str(row.mechanism_text)[:200])
    print("Actual label:", row.review_label)
    print("Predicted label:", row.targeted_prediction)

print("\nReport saved:", OUTPUT)
print("STEP 9.12 COMPLETE")
