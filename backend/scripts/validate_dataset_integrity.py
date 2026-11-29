
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "data" / "processed"

OUTPUT.mkdir(parents=True, exist_ok=True)

FILES = {
    "problems": "01_problem_statements.csv",
    "concepts": "02_scientific_concepts.csv",
    "mechanisms": "03_natural_mechanisms.csv",
    "analogies": "04_cross_domain_analogies.csv",
    "publications": "05_research_publications.csv",
    "graph": "06_knowledge_graph_relationships.csv",
    "innovations": "07_innovations_and_patents.csv",
    "materials": "08_engineering_materials.csv",
    "evaluations": "09_solution_evaluations.csv",
    "constraints": "10_constraints_and_requirements.csv",
    "fusion": "11_idea_fusion_examples.csv",
    "feedback": "12_user_feedback_and_history.csv"
}

PRIMARY_KEYS = {
    "problems": "problem_id",
    "concepts": "concept_id",
    "mechanisms": "mechanism_id",
    "analogies": "analogy_id",
    "publications": "paper_id",
    "graph": "edge_id",
    "innovations": "solution_id",
    "materials": "material_id",
    "evaluations": "evaluation_id",
    "constraints": "constraint_id",
    "fusion": "fusion_id",
    "feedback": "event_id"
}

RELATIONSHIPS = [
    ("concepts", "mechanism_id", "mechanisms", "mechanism_id"),
    ("analogies", "problem_id", "problems", "problem_id"),
    ("analogies", "mechanism_id", "mechanisms", "mechanism_id"),
    ("publications", "mechanism_id", "mechanisms", "mechanism_id"),
    ("innovations", "problem_id", "problems", "problem_id"),
    ("innovations", "analogy_id", "analogies", "analogy_id"),
    ("evaluations", "solution_id", "innovations", "solution_id"),
    ("evaluations", "problem_id", "problems", "problem_id"),
    ("constraints", "problem_id", "problems", "problem_id"),
    ("fusion", "problem_id", "problems", "problem_id"),
    ("fusion", "mechanism_id_1", "mechanisms", "mechanism_id"),
    ("fusion", "mechanism_id_2", "mechanisms", "mechanism_id"),
    ("fusion", "concept_id_1", "concepts", "concept_id"),
    ("fusion", "concept_id_2", "concepts", "concept_id"),
    ("feedback", "solution_id", "innovations", "solution_id")
]

print("\nSYNAPSE DATASET INTEGRITY VALIDATION")
print("=" * 65)

data = {}

for name, filename in FILES.items():
    path = RAW / filename
    data[name] = pd.read_csv(
        path,
        dtype=str,
        low_memory=False
    )

results = []

# -----------------------------------------
# 1. PRIMARY KEY VALIDATION
# -----------------------------------------

print("\nPRIMARY KEY VALIDATION")

for name, key in PRIMARY_KEYS.items():

    df = data[name]

    if key not in df.columns:
        print(name, ": MISSING KEY COLUMN")
        continue

    values = df[key].str.strip()
    missing = int(
        (values.isna() | values.eq("")).sum()
    )

    duplicates = int(
        values[values.notna() & values.ne("")]
        .duplicated()
        .sum()
    )

    print(
        f"{name}: missing={missing}, "
        f"duplicate_ids={duplicates}"
    )

    results.append({
        "check_type": "primary_key",
        "dataset": name,
        "column": key,
        "reference_dataset": "",
        "invalid_records": missing + duplicates
    })

# -----------------------------------------
# 2. RELATIONSHIP VALIDATION
# -----------------------------------------

print("\nRELATIONSHIP VALIDATION")

for source, source_col, target, target_col in RELATIONSHIPS:

    source_df = data[source]
    target_df = data[target]

    if (
        source_col not in source_df.columns
        or target_col not in target_df.columns
    ):
        print(
            f"{source}.{source_col}: COLUMN MISSING"
        )
        continue

    source_values = source_df[source_col].str.strip()
    target_values = set(
        target_df[target_col].dropna().str.strip()
    )

    # Missing references are reported separately.
    missing = source_values.isna() | source_values.eq("")

    invalid = (
        ~missing
        & ~source_values.isin(target_values)
    )

    invalid_count = int(invalid.sum())
    missing_count = int(missing.sum())

    print(
        f"{source}.{source_col} -> "
        f"{target}.{target_col}: "
        f"invalid={invalid_count}, "
        f"missing={missing_count}"
    )

    results.append({
        "check_type": "relationship",
        "dataset": source,
        "column": source_col,
        "reference_dataset": target,
        "invalid_records": invalid_count,
        "missing_records": missing_count
    })

# -----------------------------------------
# 3. SAVE REPORT
# -----------------------------------------

report = pd.DataFrame(results)

path = OUTPUT / "dataset_integrity_report.csv"
report.to_csv(path, index=False)

print("\nReport saved:", path)
print("\nSTEP 10.14.2 COMPLETE")
