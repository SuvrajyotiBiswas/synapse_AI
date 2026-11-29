
from pathlib import Path
import pandas as pd

from integrated_mechanism_retrieval import search_mechanisms

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = (
    ROOT / "data" / "processed"
    / "integrated_retrieval_test_results.csv"
)

queries = {
    "Robotics": (
        "How can robots move using fewer mechanical joints?"
    ),
    "Healthcare": (
        "How can muscle cramps during running be prevented?"
    ),
    "Building Cooling": (
        "How can buildings stay cool without air conditioning?"
    ),
    "Water": (
        "How can contaminated water be purified efficiently?"
    ),
    "Agriculture": (
        "How can crops be protected from excessive heat?"
    )
}

records = []

print("\nSYNAPSE INTEGRATED RETRIEVAL TEST")
print("=" * 55)

for domain, query in queries.items():
    response = search_mechanisms(
        query=query,
        top_k=5,
        min_similarity=0.30
    )

    print(f"\nDOMAIN: {domain}")
    print("Status:", response["status"])

    if not response["results"]:
        print("No candidates above threshold")

    for result in response["results"]:
        name = result["mechanism_name"]
        score = result["similarity"]
        principle = result["working_principle"]

        synthetic_text = any(
            phrase in principle.lower()
            for phrase in [
                "illustrative adaptation",
                "not experimentally validated",
                "proposed under limited budget"
            ]
        )

        print(
            f'{result["rank"]}. {name} '
            f'| {score:.4f}'
        )

        records.append({
            "domain": domain,
            "query": query,
            "rank": result["rank"],
            "mechanism_name": name,
            "similarity": score,
            "source": result["source"],
            "evidence_status": result["evidence_status"],
            "synthetic_text_flag": synthetic_text,
            "scientifically_verified": result[
                "scientifically_verified"
            ]
        })

report = pd.DataFrame(records)
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
report.to_csv(OUTPUT, index=False)

print("\nSUMMARY")
print("=" * 55)

print("Domains tested:", len(queries))
print("Candidates returned:", len(report))

if not report.empty:
    print(
        "Synthetic text flags:",
        int(report["synthetic_text_flag"].sum())
    )

    print(
        "Scientifically verified:",
        int(report["scientifically_verified"].sum())
    )

print("\nSaved:", OUTPUT)
print("\nSTEP 10.16.39 COMPLETE")
