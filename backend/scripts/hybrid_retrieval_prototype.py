import requests
from collections import Counter

BASE = "http://127.0.0.1:8000"

def base_name(text):
    text = str(text).strip()
    positions = [
        text.find(sep)
        for sep in ("\u2014", "\u2013", "\u2015", " - ")
        if sep in text
    ]
    return (text[:min(positions)] if positions else text).strip().lower()

def retrieve(endpoint, problem, top_k=10):
    response = requests.post(
        BASE + endpoint,
        json={"problem": problem, "top_k": top_k},
        timeout=90
    )
    response.raise_for_status()
    data = response.json()
    return (
        data.get("discovery", {}).get("results")
        or data.get("results")
        or []
    )

def hybrid_search(problem):
    primary = retrieve("/api/discover-experimental", problem)
    experimental = retrieve("/api/experimental/knowledge-search", problem)

    seen = set()
    supplementary = []

    for item in experimental:
        name = base_name(item.get("text", ""))
        if not name or name in seen:
            continue
        seen.add(name)
        supplementary.append({
            "name": name,
            "similarity": item.get("similarity"),
            "evidence_status": item.get("evidence_status"),
            "record_id": item.get("record_id")
        })

    print("\nPROBLEM:", problem)
    print("\nPRIMARY 65-MECHANISM RESULTS:")

    for item in primary[:5]:
        print(
            " -",
            item.get("mechanism_name")
            or item.get("title")
            or item.get("name")
            or "Unknown"
        )

    print("\nSUPPLEMENTARY 400K CANDIDATES (DEDUPLICATED):")

    for item in supplementary[:5]:
        print(
            " -",
            item["name"][:70],
            "| similarity:",
            item["similarity"],
            "| evidence:",
            item["evidence_status"]
        )

    print("\n400K RAW RESULTS:", len(experimental))
    print("400K DISTINCT BASE NAMES:", len(supplementary))
    print("400K REPEATED VARIANTS REMOVED:",
          len(experimental) - len(supplementary))

    print("\nNOTE: Supplementary candidates are not verified or")
    print("automatically considered relevant.")

if __name__ == "__main__":
    print("=== STEP 177: HYBRID RETRIEVAL PROTOTYPE ===")

    questions = [
        "How can damaged concrete repair small cracks automatically?",
        "How can robots grip fragile objects without damaging them?",
        "How can runners prevent muscle cramps during exercise?"
    ]

    for question in questions:
        print("\n" + "=" * 65)
        try:
            hybrid_search(question)
        except Exception as error:
            print("ERROR:", type(error).__name__, str(error)[:250])

    print("\nSTEP 177: COMPLETE")
