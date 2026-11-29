
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SOURCE = DATA / "expanded_mechanism_catalogue.csv"
OUTPUT = DATA / "robotics_mechanism_candidates.csv"

if not SOURCE.exists():
    raise FileNotFoundError(SOURCE)

existing = pd.read_csv(SOURCE, dtype=str).fillna("")

existing_names = set(
    existing["mechanism_name"].str.strip().str.casefold()
)

candidates = [
    (
        "Continuum robot deformation",
        "Continuous flexible structures bend to produce motion "
        "without conventional rigid joints."
    ),
    (
        "Cable-driven actuation",
        "Tensioned cables transmit forces to move robotic structures."
    ),
    (
        "Soft pneumatic actuation",
        "Pressurized air deforms flexible chambers to generate motion."
    ),
    (
        "Dielectric elastomer actuation",
        "Electric fields deform compliant polymer actuators."
    ),
    (
        "Tendon-driven motion",
        "Artificial tendons transmit actuator forces to robotic segments."
    ),
    (
        "Underactuated mechanisms",
        "Fewer actuators than degrees of freedom enable adaptive motion."
    ),
    (
        "Origami-inspired mechanisms",
        "Engineered folding patterns create controlled structural motion."
    ),
    (
        "Flexure-based joints",
        "Elastic bending replaces conventional mechanical hinges."
    ),
    (
        "Granular jamming",
        "Vacuum-induced particle jamming changes the stiffness "
        "of flexible robotic structures."
    ),
    (
        "Magnetic soft robot actuation",
        "Magnetic fields deform or move structures containing "
        "magnetically responsive materials."
    )
]

records = []

for name, principle in candidates:
    if name.casefold() not in existing_names:
        records.append({
            "mechanism_name": name,
            "scientific_domain": "Robotics & Mechanics",
            "working_principle": principle,
            "research_title": "",
            "research_doi": "",
            "evidence_status": "needs_verification",
            "review_status": "pending_review"
        })

df = pd.DataFrame(records)
df.to_csv(OUTPUT, index=False)

print("\nSYNAPSE ROBOTICS MECHANISM EXPANSION")
print("=" * 55)

print("Existing mechanisms:", len(existing))
print("New robotics candidates:", len(df))

print("\nNEW MECHANISMS")
for name in df["mechanism_name"]:
    print("-", name)

print("\nSaved:", OUTPUT)
print("\nSTEP 10.16.23 COMPLETE")
