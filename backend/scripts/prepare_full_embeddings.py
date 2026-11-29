from pathlib import Path
import pandas as pd

ROOT = Path("data/raw")
OUT = Path("data/processed")
OUT.mkdir(parents=True, exist_ok=True)

FIELDS = {
    "01_problem_statements.csv": ["title", "problem_description", "desired_outcome"],
    "02_scientific_concepts.csv": ["concept_name", "definition"],
    "03_natural_mechanisms.csv": ["name", "working_principle"],
    "04_cross_domain_analogies.csv": ["shared_principle", "proposed_transfer"],
    "05_research_publications.csv": ["title", "abstract"],
    "06_knowledge_graph_relationships.csv": ["relationship", "explanation"],
    "07_innovations_and_patents.csv": ["solution_title", "description"],
    "08_engineering_materials.csv": ["material_name", "qualitative_properties"],
    "09_solution_evaluations.csv": ["explanation"],
    "10_constraints_and_requirements.csv": ["constraint_description"],
    "11_idea_fusion_examples.csv": ["proposed_innovation", "common_principle"],
    "12_user_feedback_and_history.csv": ["comment"],
}

ID_FIELDS = {
    "01_problem_statements.csv": "problem_id",
    "02_scientific_concepts.csv": "concept_id",
    "03_natural_mechanisms.csv": "mechanism_id",
    "04_cross_domain_analogies.csv": "analogy_id",
    "05_research_publications.csv": "paper_id",
    "06_knowledge_graph_relationships.csv": "edge_id",
    "07_innovations_and_patents.csv": "solution_id",
    "08_engineering_materials.csv": "material_id",
    "09_solution_evaluations.csv": "evaluation_id",
    "10_constraints_and_requirements.csv": "constraint_id",
    "11_idea_fusion_examples.csv": "fusion_id",
    "12_user_feedback_and_history.csv": "event_id",
}

records = []

for filename, columns in FIELDS.items():
    df = pd.read_csv(ROOT / filename, low_memory=False)

    text_df = df[columns].astype("string").fillna("")
    texts = text_df.agg(" ".join, axis=1).str.strip()

    ids = df[ID_FIELDS[filename]].astype(str)

    for record_id, value in zip(ids, texts):
        if value:
            records.append({
                "source_file": filename,
                "record_id": record_id,
                "text": value,
                "provenance": "synthetic_unverified",
            })

    print(f"Processed: {filename}")

result = pd.DataFrame(records)

print("\nOriginal searchable records:", len(result))

# Deduplicate exact text, retaining the first source record.
unique = result.drop_duplicates(subset=["text"]).reset_index(drop=True)

print("Unique texts:", len(unique))
print("Duplicates removed:", len(result) - len(unique))

path = OUT / "synapse_embedding_inventory.csv"
unique.to_csv(path, index=False)

print("\nSaved:", path)
print("Preparation complete. Existing model unchanged.")
