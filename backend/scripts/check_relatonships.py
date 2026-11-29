
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw"

files = {
    "problems": "01_problem_statements.csv",
    "mechanisms": "03_natural_mechanisms.csv",
    "analogies": "04_cross_domain_analogies.csv",
    "solutions": "07_innovations_and_patents.csv",
    "evaluations": "09_solution_evaluations.csv",
}

tables = {
    name: pd.read_csv(
        RAW / filename,
        dtype=str,
        keep_default_na=False
    )
    for name, filename in files.items()
}

checks = [
    ("analogies", "problem_id", "problems", "problem_id"),
    ("analogies", "mechanism_id", "mechanisms", "mechanism_id"),
    ("solutions", "problem_id", "problems", "problem_id"),
    ("solutions", "analogy_id", "analogies", "analogy_id"),
    ("evaluations", "solution_id", "solutions", "solution_id"),
]

print("\nSYNAPSE RELATIONSHIP VERIFICATION\n")

for child, field, parent, parent_id in checks:
    if field not in tables[child].columns:
        print(f"SKIP: {child}.{field} missing")
        continue

    if parent_id not in tables[parent].columns:
        print(f"SKIP: {parent}.{parent_id} missing")
        continue

    valid_ids = set(tables[parent][parent_id])

    values = tables[child][field]

    broken = (
        values.ne("")
        & ~values.isin(valid_ids)
    ).sum()

    print(
        f"{child}.{field} -> {parent}.{parent_id}: "
        f"{broken} broken references"
    )

print("\nRelationship verification complete!")
