
from pathlib import Path
import sqlite3
import pandas as pd

# ------------------------------------------
# 1. DATABASE CONNECTION
# ------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

DB_PATH = (
    ROOT / "data" / "processed" /
    "synapse_knowledge.db"
)

if not DB_PATH.exists():
    raise FileNotFoundError(DB_PATH)

conn = sqlite3.connect(DB_PATH)

print("\nSYNAPSE MULTI-DATASET QUERY TEST")
print("=" * 65)

# ------------------------------------------
# 2. QUERY 1: PROBLEMS + ANALOGIES
# ------------------------------------------

print("\nQUERY 1: PROBLEMS AND ANALOGIES")

query1 = """
SELECT
    p.problem_id,
    p.title AS problem_title,
    a.analogy_id,
    a.mechanism_name,
    a.proposed_transfer
FROM problems p
JOIN analogies a
    ON p.problem_id = a.problem_id
LIMIT 5
"""

df1 = pd.read_sql_query(query1, conn)
print(df1.to_string(index=False))

# ------------------------------------------
# 3. QUERY 2: MECHANISMS + CONCEPTS
# ------------------------------------------

print("\nQUERY 2: MECHANISMS AND CONCEPTS")

query2 = """
SELECT
    m.mechanism_id,
    m.name AS mechanism_name,
    c.concept_name,
    c.definition
FROM mechanisms m
JOIN concepts c
    ON m.mechanism_id = c.mechanism_id
LIMIT 5
"""

df2 = pd.read_sql_query(query2, conn)
print(df2.to_string(index=False))

# ------------------------------------------
# 4. QUERY 3: MECHANISMS + PUBLICATIONS
# ------------------------------------------

print("\nQUERY 3: MECHANISMS AND PUBLICATIONS")

query3 = """
SELECT
    m.name AS mechanism_name,
    r.title AS publication_title,
    r.publication_year,
    r.evidence_status
FROM mechanisms m
JOIN publications r
    ON m.mechanism_id = r.mechanism_id
LIMIT 5
"""

df3 = pd.read_sql_query(query3, conn)
print(df3.to_string(index=False))

# ------------------------------------------
# 5. QUERY 4: PROBLEMS + SOLUTIONS
# ------------------------------------------

print("\nQUERY 4: PROBLEMS AND SOLUTIONS")

query4 = """
SELECT
    p.title AS problem_title,
    i.solution_title,
    i.implementation_stage,
    i.validation_status
FROM problems p
JOIN innovations i
    ON p.problem_id = i.problem_id
LIMIT 5
"""

df4 = pd.read_sql_query(query4, conn)
print(df4.to_string(index=False))

# ------------------------------------------
# 6. QUERY 5: SOLUTIONS + EVALUATIONS
# ------------------------------------------

print("\nQUERY 5: SOLUTIONS AND EVALUATIONS")

query5 = """
SELECT
    i.solution_title,
    e.relevance_0_10,
    e.novelty_0_10,
    e.feasibility_0_10,
    e.evaluation_status
FROM innovations i
JOIN evaluations e
    ON i.solution_id = e.solution_id
LIMIT 5
"""

df5 = pd.read_sql_query(query5, conn)
print(df5.to_string(index=False))

# ------------------------------------------
# 7. SUMMARY
# ------------------------------------------

results = {
    "Problems + Analogies": len(df1),
    "Mechanisms + Concepts": len(df2),
    "Mechanisms + Publications": len(df3),
    "Problems + Solutions": len(df4),
    "Solutions + Evaluations": len(df5)
}

print("\n" + "=" * 65)
print("QUERY TEST SUMMARY")

for name, count in results.items():
    print(f"{name}: {count} sample rows")

conn.close()

print("\nSTEP 10.15.2 COMPLETE")
