
from pathlib import Path
import random
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data" / "processed"

random.seed(42)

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

linked = pd.read_csv(
    DATA / "training_candidates.csv",
    dtype=str,
    keep_default_na=False
)

existing = set(zip(
    linked["problem_id"],
    linked["mechanism_id"]
))

problem_rows = problems[
    ["problem_id", "combined_text"]
].drop_duplicates("problem_id")

mechanism_rows = mechanisms[
    ["mechanism_id", "combined_text"]
].drop_duplicates("mechanism_id")

problem_rows = problem_rows[
    problem_rows["combined_text"].str.strip().ne("")
]

mechanism_rows = mechanism_rows[
    mechanism_rows["combined_text"].str.strip().ne("")
]

problem_records = problem_rows.to_dict("records")
mechanism_records = mechanism_rows.to_dict("records")

new_pairs = []
seen = set()

TARGET = 300
MAX_ATTEMPTS = 100000

for _ in range(MAX_ATTEMPTS):
    if len(new_pairs) >= TARGET:
        break

    p = random.choice(problem_records)
    m = random.choice(mechanism_records)

    key = (p["problem_id"], m["mechanism_id"])

    if key in existing or key in seen:
        continue

    seen.add(key)

    new_pairs.append({
        "problem_id": p["problem_id"],
        "mechanism_id": m["mechanism_id"],
        "problem_text": p["combined_text"],
        "mechanism_text": m["combined_text"],
        "review_label": "",
        "review_status": "pending",
        "reviewer_notes": ""
    })

if len(new_pairs) < TARGET:
    raise RuntimeError(
        f"Only generated {len(new_pairs)} pairs"
    )

output = DATA / "additional_review_sample.csv"

pd.DataFrame(new_pairs).to_csv(
    output,
    index=False,
    encoding="utf-8"
)

print("Additional review pairs:", len(new_pairs))
print("Saved:", output)
