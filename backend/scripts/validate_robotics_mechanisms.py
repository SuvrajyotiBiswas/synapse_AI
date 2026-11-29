
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SOURCE = DATA / "robotics_mechanism_candidates.csv"
EXISTING = DATA / "expanded_mechanism_catalogue.csv"
OUTPUT = DATA / "robotics_mechanism_validation.csv"

for path in [SOURCE, EXISTING]:
    if not path.exists():
        raise FileNotFoundError(path)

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
        issues.append("Missing mechanism name")

    if not principle:
        issues.append("Missing working principle")

    if normalized in existing_names:
        issues.append("Already exists in catalogue")

    if normalized in seen:
        issues.append("Duplicate robotics candidate")

    if row["evidence_status"].strip() != "needs_verification":
        issues.append("Unexpected evidence status")

    if row["review_status"].strip() != "pending_review":
        issues.append("Unexpected review status")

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

print("\nSYNAPSE ROBOTICS MECHANISM VALIDATION")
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
print("\nSTEP 10.16.24 COMPLETE")
