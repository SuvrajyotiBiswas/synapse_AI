from pathlib import Path
import re
import threading
import time

import numpy as np

import experimental_65_retrieval as primary_engine
import experimental_400k_retrieval as knowledge_engine

from integrated_mechanism_retrieval import load_classifier


INDEX_NAME = "hybrid_65_400k"

SEMANTIC_WEIGHT = 0.40
CLASSIFIER_WEIGHT = 0.60

MECHANISM_SOURCE = "03_natural_mechanisms.csv"

_lock = threading.RLock()


def normalize_name(name):
    return re.sub(
        r"\s+", " ", str(name).strip().casefold()
    )


def extract_base_name(text):
    parts = re.split(
        r"\s*[\u2014\u2013\u2015]\s*|\s+-\s+",
        str(text),
        maxsplit=1
    )

    if len(parts) < 2:
        return ""

    name = parts[0].strip()

    if not name or len(name) > 150:
        return ""

    return name


def encode_texts(texts):
    return np.asarray(
        primary_engine._model.encode(
            texts,
            batch_size=16,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False
        ),
        dtype=np.float32
    )


def retrieve_knowledge_candidates(
    query_vector,
    min_similarity
):
    knowledge_engine.load_engine()

    index = knowledge_engine._index
    metadata = knowledge_engine._metadata

    if index.d != len(query_vector):
        raise ValueError("FAISS dimension mismatch")

    if len(metadata) != index.ntotal:
        raise ValueError("FAISS metadata mismatch")

    search_vector = np.ascontiguousarray(
        query_vector.reshape(1, -1),
        dtype=np.float32
    )

    distinct = {}
    inspected = 0
    mechanism_records = 0

    # Expand the search when repeated synthetic
    # variants dominate the highest-ranked records.
    for search_k in (512, 2048, 8192):

        search_k = min(search_k, index.ntotal)

        scores, indices = index.search(
            search_vector,
            search_k
        )

        distinct = {}
        inspected = 0
        mechanism_records = 0

        for idx, score in zip(
            indices[0], scores[0]
        ):
            if idx < 0 or score < min_similarity:
                continue

            inspected += 1

            row = metadata.iloc[int(idx)]

            source = str(
                row["source_file"]
            ).replace("\\", "/").split("/")[-1]

            # Never treat problem statements,
            # feedback or publications as mechanisms.
            if source.casefold() != MECHANISM_SOURCE:
                continue

            mechanism_records += 1

            text = str(row["text"])
            name = extract_base_name(text)
            key = normalize_name(name)

            if not key or key in distinct:
                continue

            distinct[key] = {
                "mechanism_name": name,
                "scientific_domain": "Unspecified",
                "working_principle": (
                    "Unverified synthetic mechanism record: "
                    + text[:700]
                ),
                "source": "400k_knowledge_index",
                "evidence_status": "synthetic_unverified",
                "scientifically_verified": False,
                "similarity": round(float(score), 4),
                "knowledge_record_id": str(
                    row["record_id"]
                ),
                "knowledge_source_file": source,
                "knowledge_similarity": round(
                    float(score), 4
                ),
                "retrieval_sources": ["400k_index"]
            }

        if len(distinct) >= 15:
            break

    stats = {
        "total_indexed_records": int(index.ntotal),
        "search_depth": int(search_k),
        "records_above_threshold": inspected,
        "mechanism_records_found": mechanism_records,
        "distinct_knowledge_mechanisms": len(distinct)
    }

    return list(distinct.values()), stats


def rerank_candidates(problem, candidates):
    if not candidates:
        return []

    classifier = load_classifier()

    texts = [
        item["mechanism_name"] + ". "
        + item["working_principle"]
        for item in candidates
    ]

    vectors = encode_texts([problem] + texts)

    query = vectors[0]
    mechanisms = vectors[1:]

    queries = np.repeat(
        query.reshape(1, -1),
        len(candidates),
        axis=0
    )

    cosine = np.sum(
        queries * mechanisms,
        axis=1
    )

    features = np.hstack([
        np.abs(queries - mechanisms),
        queries * mechanisms,
        cosine.reshape(-1, 1)
    ]).astype(np.float32)

    if features.shape[1] != classifier.n_features_in_:
        raise ValueError(
            "Classifier feature dimension mismatch"
        )

    probabilities = classifier.predict_proba(
        features
    )

    classes = list(classifier.classes_)

    for i, item in enumerate(candidates):

        p0 = float(
            probabilities[i, classes.index(0)]
        )
        p1 = float(
            probabilities[i, classes.index(1)]
        )
        p2 = float(
            probabilities[i, classes.index(2)]
        )

        relevance = 0.5 * p1 + p2

        semantic = float(
            np.clip(cosine[i], -1, 1)
        )

        semantic_normalized = (
            semantic + 1
        ) / 2

        final_score = (
            SEMANTIC_WEIGHT * semantic_normalized
            + CLASSIFIER_WEIGHT * relevance
        )

        item["semantic_score"] = round(
            semantic, 4
        )

        item["relevance_score"] = round(
            relevance, 4
        )

        item["hybrid_score"] = round(
            final_score, 4
        )

        item["predicted_relevance"] = int(
            classes[np.argmax(probabilities[i])]
        )

        item["class_probabilities"] = {
            "0": round(p0, 4),
            "1": round(p1, 4),
            "2": round(p2, 4)
        }

    return sorted(
        candidates,
        key=lambda item: (
            item["hybrid_score"],
            item["semantic_score"]
        ),
        reverse=True
    )


def select_diverse_results(ranked, top_k):
    remaining = list(ranked)
    selected = []
    domain_counts = {}

    while remaining and len(selected) < top_k:

        def selection_score(item):
            domain = item["scientific_domain"]

            penalty = (
                0.03 * domain_counts.get(domain, 0)
            )

            return item["hybrid_score"] - penalty

        best = max(
            remaining,
            key=selection_score
        )

        remaining.remove(best)

        domain = best["scientific_domain"]

        domain_counts[domain] = (
            domain_counts.get(domain, 0) + 1
        )

        best["rank"] = len(selected) + 1
        selected.append(best)

    return selected


def search_hybrid(
    query,
    top_k=5,
    min_similarity=0.30
):
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query cannot be empty")

    if not 1 <= top_k <= 10:
        raise ValueError("top_k must be between 1 and 10")

    if not -1 <= min_similarity <= 1:
        raise ValueError("Invalid similarity threshold")

    started = time.perf_counter()

    with _lock:

        _progress_event(
            "catalogue_retrieval",
            "running",
            "Searching 65-mechanism catalogue"
        )

        primary = primary_engine.search_mechanisms_65(
            query=query,
            top_k=65,
            min_similarity=min_similarity
        )

        candidates = {}

        for item in primary["results"]:
            item = dict(item)
            item["retrieval_sources"] = [
                "65_catalogue"
            ]

            key = normalize_name(
                item["mechanism_name"]
            )

            candidates[key] = item

        primary_count = len(candidates)

        _progress_event(
            "catalogue_retrieval",
            "completed",
            f"Retrieved {primary_count} catalogue candidates"
        )

        knowledge_status = "success"
        knowledge_stats = {}
        knowledge = []
        overlap_count = 0

        try:
            _progress_event(
                "knowledge_retrieval",
                "running",
                "Searching 400K knowledge index"
            )

            query_vector = encode_texts([query])[0]

            knowledge, knowledge_stats = (
                retrieve_knowledge_candidates(
                    query_vector,
                    min_similarity
                )
            )

            if not knowledge:
                knowledge_status = (
                    "no_mechanism_matches"
                )

        except Exception as exc:
            knowledge_status = "unavailable"

            print(
                "Hybrid knowledge retrieval fallback:",
                type(exc).__name__
            )

        _progress_event(
            "knowledge_retrieval",
            "degraded" if knowledge_status == "unavailable"
            else "completed",
            f"Knowledge search: {knowledge_status}; "
            f"{len(knowledge)} candidates"
        )

        for item in knowledge:

            key = normalize_name(
                item["mechanism_name"]
            )

            if key in candidates:
                existing = candidates[key]

                existing["retrieval_sources"].append(
                    "400k_index"
                )

                existing["knowledge_record_id"] = (
                    item["knowledge_record_id"]
                )

                existing["knowledge_source_file"] = (
                    item["knowledge_source_file"]
                )

                existing["knowledge_similarity"] = (
                    item["knowledge_similarity"]
                )

                overlap_count += 1

            else:
                candidates[key] = item

        pool = list(candidates.values())

        ranking_mode = "classifier_hybrid"

        try:
            _progress_event(
                "classifier_reranking",
                "running",
                f"Reranking {len(pool)} unique candidates"
            )

            ranked = rerank_candidates(query, pool)

        except Exception as exc:
            ranking_mode = "semantic_fallback"

            print(
                "Hybrid classifier fallback:",
                type(exc).__name__
            )

            for item in pool:
                item["hybrid_score"] = round(
                    (item["similarity"] + 1) / 2,
                    4
                )

                item["semantic_score"] = (
                    item["similarity"]
                )

                item["relevance_score"] = None
                item["predicted_relevance"] = None
                item["class_probabilities"] = None

            ranked = sorted(
                pool,
                key=lambda item: item["hybrid_score"],
                reverse=True
            )

        _progress_event(
            "classifier_reranking",
            "completed" if ranking_mode == "classifier_hybrid"
            else "degraded",
            f"Ranking mode: {ranking_mode}"
        )

        results = select_diverse_results(
            ranked,
            top_k
        )

        _progress_event(
            "hybrid_retrieval",
            "completed",
            f"Selected {len(results)} mechanisms"
        )

        return {
            "query": query,
            "index": INDEX_NAME,
            "status": (
                "candidates_found"
                if results
                else "no_match_above_threshold"
            ),
            "ranking_mode": ranking_mode,
            "knowledge_status": knowledge_status,
            "results": results,
            "retrieval_stats": {
                **knowledge_stats,
                "primary_candidates": primary_count,
                "knowledge_candidates": len(knowledge),
                "overlapping_mechanisms": overlap_count,
                "unique_candidates": len(pool),
                "returned_candidates": len(results),
                "returned_400k_linked": sum(
                    "400k_index" in item["retrieval_sources"]
                    for item in results
                ),
                "elapsed_seconds": round(
                    time.perf_counter() - started,
                    3
                )
            },
            "warning": (
                "Experimental hybrid retrieval. "
                "Synthetic records, semantic similarity "
                "and classifier scores do not establish "
                "scientific validity or feasibility."
            )
        }


def _progress_event(stage, status, message):

    try:
        from api.progress_service import emit_progress
    except ModuleNotFoundError as exc:
        if exc.name in ("api", "api.progress_service"):
            return
        raise

    emit_progress(stage, status, message)
