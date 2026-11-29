
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data" / "processed"

OUTPUT = DATA / "training_candidates.csv"

problems = pd.read_csv(
    DATA / "01_problem_statements.csv",
    dtype=str,
    keep_default_na=False
)

mechanisms = pd.read_csv(
    DATA / "03_natural_mechanisms.csv",
    dtype=str,
    keep_default_na=False
)

analogies = pd.read_csv(
    DATA / "04_cross_domain_analogies.csv",
    dtype=str,
    keep_default_na=False
)

# Validate essential relationship columns.
required = [
    (problems, "problem_id"),
    (mechanisms, "mechanism_id"),
    (analogies, "problem_id"),
    (analogies, "mechanism_id"),
]

for table, column in required:
    if column not in table.columns:
        raise ValueError(
            f"Required column missing: {column}"
        )

# Build text lookup tables.
problem_text = problems[
    ["problem_id", "combined_text"]
].rename(columns={
    "combined_text": "problem_text"
})

mechanism_text = mechanisms[
    ["mechanism_id", "combined_text"]
].rename(columns={
    "combined_text": "mechanism_text"
})

# Join existing analogy relationships.
pairs = analogies.merge(
    problem_text,
    on="problem_id",
    how="inner"
).merge(
    mechanism_text,
    on="mechanism_id",
    how="inner"
)

# Keep original relationship IDs and useful metadata.
columns = [
    "problem_id",
    "mechanism_id",
    "problem_text",
    "mechanism_text",
]

for optional in [
    "analogy_id",
    "shared_principle",
    "proposed_transfer",
    "data_provenance"
]:
    if optional in pairs.columns:
        columns.append(optional)

pairs = pairs[columns].copy()

# Remove unusable or duplicate text pairs.
pairs = pairs[
    pairs["problem_text"].str.strip().ne("")
    & pairs["mechanism_text"].str.strip().ne("")
]

pairs = pairs.drop_duplicates(
    subset=["problem_id", "mechanism_id"]
)

# No automatic relevance labels:
# synthetic analogies are not verified ground truth.
pairs["review_label"] = ""
pairs["review_status"] = "pending"

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

pairs.to_csv(
    OUTPUT,
    index=False,
    encoding="utf-8"
)

print("=" * 55)
print("SYNAPSE TRAINING CANDIDATES CREATED")
print("Candidate pairs:", f"{len(pairs):,}")
print("Saved to:", OUTPUT)
print("=" * 55)
