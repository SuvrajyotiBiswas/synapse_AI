
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SOURCE = DATA / "healthcare_mechanism_candidates.csv"
EXISTING = DATA / "mechanism_expansion_queue.csv"

OUTPUT = DATA / "healthcare_mechanism_validation.csv"

candidates = pd.read_csv(SOURCE, dtype=str).fillna("")
existing = pd.read_csv(EXISTING, dtype=str).fillna("")

required = {
    "mechanism_name",
    "scientific_domain",
    "working_principle",
    "evidence_status",
    "review_status"
}

missing = required - set(candidates.columns)
if missing:
    raise ValueError(f"Missing columns: {sorted(missing)}")

existing_names = set(
    existing["mechanism_name"].str.strip().str.casefold()
)

seen = set()
results = []

for _, row in candidates.iterrows():
    name = row["mechanism_name"].strip()
    principle = row["working_principle"].strip()
    normalized = name.casefold()

    issues = []

    if not name:
        issues.append("Missing name")

    if not principle:
        issues.append("Missing working principle")

    if normalized in existing_names:
        issues.append("Already exists in catalogue")

    if normalized in seen:
        issues.append("Duplicate candidate")

    if row["evidence_status"] != "needs_verification":
        issues.append("Unexpected evidence status")

    seen.add(normalized)

    results.append({
        **row.to_dict(),
        "validation_status": (
            "Needs scientific review"
            if not issues else "Needs correction"
        ),
        "validation_issues": "; ".join(issues)
    })

report = pd.DataFrame(results)
report.to_csv(OUTPUT, index=False)

print("\nSYNAPSE HEALTHCARE MECHANISM VALIDATION")
print("=" * 55)

print("Total candidates:", len(report))
print(
    "Structurally valid:",
    (report["validation_status"] == "Needs scientific review").sum()
)
print(
    "Needs correction:",
    (report["validation_status"] == "Needs correction").sum()
)

print("\nSaved:", OUTPUT)
print("\nSTEP 10.16.12 COMPLETE")
