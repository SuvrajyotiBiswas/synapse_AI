
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SOURCE = DATA / "mechanism_expansion_queue.csv"
OUTPUT = DATA / "healthcare_mechanism_candidates.csv"

new_mechanisms = [
    ("Electrolyte homeostasis",
     "Regulation of sodium, potassium and calcium concentrations."),
    ("Neuromuscular excitation",
     "Electrical signaling between motor neurons and muscle fibers."),
    ("Muscle fatigue regulation",
     "Physiological processes influencing muscle force and fatigue."),
    ("Thermoregulatory sweating",
     "Evaporative heat loss through sweat production."),
    ("Hydration and fluid balance",
     "Regulation of body water through intake and excretion."),
    ("Muscle energy metabolism",
     "ATP production and utilization during muscular activity."),
    ("Oxygen transport",
     "Transport of oxygen through blood to active tissues."),
    ("Proprioceptive feedback",
     "Sensory feedback about muscle length, tension and position."),
    ("Muscle recovery and repair",
     "Cellular processes involved in repairing exercise-related damage."),
    ("Peripheral blood flow regulation",
     "Adjustment of blood vessel diameter to regulate tissue perfusion.")
]

existing = pd.read_csv(SOURCE, dtype=str).fillna("")

existing_names = set(
    existing["mechanism_name"].str.strip().str.lower()
)

records = []

for name, principle in new_mechanisms:
    if name.lower() not in existing_names:
        records.append({
            "mechanism_name": name,
            "scientific_domain": "Healthcare & Physiology",
            "working_principle": principle,
            "research_title": "",
            "research_doi": "",
            "evidence_status": "needs_verification",
            "review_status": "pending_review"
        })

df = pd.DataFrame(records)
df.to_csv(OUTPUT, index=False)

print("\nSYNAPSE HEALTHCARE MECHANISM EXPANSION")
print("=" * 55)
print("Existing base mechanisms:", len(existing_names))
print("New healthcare candidates:", len(df))

print("\nNEW MECHANISMS")
for name in df["mechanism_name"]:
    print("-", name)

print("\nSaved:", OUTPUT)
print("\nSTEP 10.16.11 COMPLETE")
