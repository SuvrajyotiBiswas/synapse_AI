
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SOURCE = DATA / "mechanism_expansion_queue.csv"
OUTPUT = DATA / "mechanism_domain_coverage.csv"

df = pd.read_csv(SOURCE, dtype=str).fillna("")

# Suggested domains for future scientific expansion
domains = {
    "Healthcare & Physiology": [
        "muscle", "nerve", "blood", "physiological",
        "metabolism", "oxygen", "hydration"
    ],
    "Thermal Engineering": [
        "thermal", "heat", "cooling", "phase-change"
    ],
    "Fluid Mechanics": [
        "airflow", "ventilation", "fluid", "flow"
    ],
    "Robotics & Mechanics": [
        "actuation", "compliant", "adhesion",
        "mechanical", "lattice"
    ],
    "Water & Environment": [
        "filtration", "membrane", "wetland",
        "adsorption", "water"
    ],
    "Energy Systems": [
        "energy", "solar", "regenerative",
        "battery"
    ],
    "Agriculture": [
        "crop", "plant", "irrigation",
        "soil"
    ],
    "Biomimicry": [
        "gecko", "lotus", "termite",
        "ant colony"
    ]
}

results = []

for domain, keywords in domains.items():
    count = 0

    for _, row in df.iterrows():
        text = (
            row["mechanism_name"] + " " +
            row["existing_description"]
        ).lower()

        if any(keyword in text for keyword in keywords):
            count += 1

    results.append({
        "scientific_domain": domain,
        "keyword_matched_mechanisms": count,
        "coverage_status": (
            "Low keyword coverage" if count < 5
            else "Some keyword coverage"
        )
    })

report = pd.DataFrame(results)
report.to_csv(OUTPUT, index=False)

print("\nSYNAPSE SCIENTIFIC DOMAIN COVERAGE")
print("=" * 55)
print(report.to_string(index=False))

print("\nSaved:", OUTPUT)
print("\nSTEP 10.16.10 COMPLETE")
