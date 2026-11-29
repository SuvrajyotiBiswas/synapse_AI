import time
import re
import threading

import numpy as np

from .research_service import search_scientific_papers

import experimental_65_retrieval as engine


_lock = threading.RLock()


def clean_text(value):
    return re.sub(
        r"\s+", " ", str(value or "")
    ).strip()


def publication_key(paper):

    doi = clean_text(
        paper.get("doi")
    ).casefold()

    if doi:
        doi = re.sub(
            r"^(https?://(dx\.)?doi\.org/|doi:\s*)",
            "",
            doi
        )
        return "doi:" + doi

    return "title:" + clean_text(
        paper.get("title")
    ).casefold()


def build_queries(problem, innovation, mechanisms):

    title = clean_text(
        innovation.get("innovation_title")
    )

    names = [
        clean_text(item.get("mechanism_name"))
        for item in mechanisms[:3]
        if isinstance(item, dict)
        and item.get("mechanism_name")
    ]

    candidates = [
        title or clean_text(problem),
        clean_text(problem)[:120]
        + " "
        + " ".join(names[:2])
    ]

    queries = []
    seen = set()

    for candidate in candidates:

        query = clean_text(candidate)[:180]

        if query and query.casefold() not in seen:
            seen.add(query.casefold())
            queries.append(query)

    return queries[:2]


def assess_novelty(problem, innovation, mechanisms=None):

    started = time.perf_counter()

    if not isinstance(innovation, dict):
        raise ValueError("Invalid innovation")

    mechanisms = mechanisms or []

    title = clean_text(
        innovation.get("innovation_title")
    )

    solution = clean_text(
        innovation.get("proposed_solution")
    )

    principle = clean_text(
        innovation.get("working_principle")
    )

    innovation_text = ". ".join(
        text for text in [
            title,
            principle[:600],
            solution[:600]
        ]
        if text
    )

    if not innovation_text:
        raise ValueError("Innovation text is empty")

    queries = build_queries(
        problem,
        innovation,
        mechanisms
    )

    papers = []
    seen = set()
    search_reports = []

    for query in queries:

        response = search_scientific_papers(
            query=query,
            limit=5
        )

        retrieved = response.get("papers", [])

        search_reports.append({
            "query": query,
            "status": response.get(
                "status", "unavailable"
            ),
            "papers_found": len(retrieved)
        })

        for paper in retrieved:

            key = publication_key(paper)

            if key in seen:
                continue

            seen.add(key)

            papers.append({
                **paper,
                "matched_query": query
            })

    successful_searches = sum(
        report["status"] in {
            "success", "no_results"
        }
        for report in search_reports
    )

    result = {
        "method": (
            "openalex_literature_semantic_comparison"
        ),
        "innovation_title": title,
        "queries": search_reports,
        "queries_attempted": len(queries),
        "successful_searches": successful_searches,
        "unique_publications": len(papers),
        "patent_search_performed": False,
        "scientifically_verified": False,
        "novelty_confirmed": False,
        "closest_publications": [],
        "maximum_similarity": None,
        "mean_similarity": None,
        "publications_with_abstracts": 0,
        "limitations": [
            "Only a limited OpenAlex literature sample was searched.",
            "Semantic similarity does not establish originality.",
            "Publication abstracts may be missing or truncated.",
            "Full-text scientific claims were not independently reviewed.",
            "Patent databases were not searched.",
            "The embedding model is not validated for patentability assessment."
        ]
    }

    if not papers:

        result["status"] = (
            "no_publications_found"
            if successful_searches
            else "research_unavailable"
        )

        result["assessment"] = (
            "Insufficient literature evidence. "
            "No novelty conclusion can be made."
        )

        result["elapsed_seconds"] = round(
            time.perf_counter() - started, 3
        )

        return result

    result["publications_with_abstracts"] = sum(
        bool(clean_text(paper.get("abstract")))
        for paper in papers
    )

    paper_texts = [
        clean_text(paper.get("title"))
        + ". "
        + clean_text(paper.get("abstract"))
        for paper in papers
    ]

    try:

        with _lock:

            engine.load_engine()

            vectors = np.asarray(
                engine._model.encode(
                    [innovation_text] + paper_texts,
                    batch_size=16,
                    normalize_embeddings=True,
                    convert_to_numpy=True,
                    show_progress_bar=False
                ),
                dtype=np.float32
            )

            similarities = np.clip(
                vectors[1:] @ vectors[0],
                -1,
                1
            )

        ranked = []

        for paper, score in zip(
            papers, similarities
        ):

            ranked.append({
                **paper,
                "semantic_similarity": round(
                    float(score), 4
                ),
                "comparison_basis": (
                    "title_and_abstract_excerpt"
                    if paper.get("abstract")
                    else "title_only"
                )
            })

        ranked.sort(
            key=lambda paper: paper[
                "semantic_similarity"
            ],
            reverse=True
        )

        for rank, paper in enumerate(ranked, 1):
            paper["rank"] = rank

        result["status"] = (
            "completed"
            if successful_searches == len(queries)
            else "partial_coverage"
        )

        result["closest_publications"] = ranked[:5]

        result["maximum_similarity"] = round(
            float(np.max(similarities)), 4
        )

        result["mean_similarity"] = round(
            float(np.mean(similarities)), 4
        )

        result["assessment"] = (
            "Potential literature overlap identified. "
            "Review the closest publications to determine "
            "whether the proposed mechanism, implementation "
            "or application has already been reported. "
            "Scientific novelty remains unconfirmed."
        )

    except Exception as exc:

        print(
            "Novelty similarity unavailable:",
            type(exc).__name__
        )

        result["status"] = "similarity_unavailable"

        result["closest_publications"] = papers[:5]

        result["assessment"] = (
            "Publications were retrieved, but semantic "
            "comparison could not be completed."
        )

    result["elapsed_seconds"] = round(
        time.perf_counter() - started, 3
    )

    return result
