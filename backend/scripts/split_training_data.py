
from pathlib import Path
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data" / "processed"

df = pd.read_csv(
    DATA / "reviewed_pairs.csv",
    dtype=str,
    keep_default_na=False
)

df = df[
    (df["review_status"].str.strip().str.lower() == "reviewed")
    & df["review_label"].isin(["0", "1", "2"])
].copy()

df = df.drop_duplicates(
    subset=["problem_id", "mechanism_id"]
)

if len(df) < 100:
    raise ValueError("Not enough reviewed examples")

if df["problem_id"].nunique() < 10:
    raise ValueError("Need at least 10 distinct problems")

# First split: 70% train, 30% temporary
splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.30,
    random_state=42
)

train_idx, temp_idx = next(
    splitter.split(df, groups=df["problem_id"])
)

train = df.iloc[train_idx].copy()
temp = df.iloc[temp_idx].copy()

# Second split: divide temporary data into
# validation and testing sets.
splitter2 = GroupShuffleSplit(
    n_splits=1,
    test_size=0.50,
    random_state=42
)

val_idx, test_idx = next(
    splitter2.split(temp, groups=temp["problem_id"])
)

validation = temp.iloc[val_idx].copy()
test = temp.iloc[test_idx].copy()

for name, table in [
    ("train", train),
    ("validation", validation),
    ("test", test)
]:
    output = DATA / f"{name}_pairs.csv"

    table.to_csv(
        output,
        index=False,
        encoding="utf-8"
    )

    print(f"\n{name.upper()}: {len(table)}")
    print(table["review_label"].value_counts())
    print("Saved:", output)

# Verify problem IDs do not overlap.
sets = [
    set(table["problem_id"])
    for table in [train, validation, test]
]

assert not (sets[0] & sets[1])
assert not (sets[0] & sets[2])
assert not (sets[1] & sets[2])

print("\nDATA SPLITTING COMPLETE")
print("No overlapping problem IDs.")
