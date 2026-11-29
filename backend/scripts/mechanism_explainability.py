import re
import threading

import numpy as np
import experimental_65_retrieval as engine


_lock = threading.RLock()

STOPWORDS = {
    "a", "an", "the", "is", "are", "was",
    "were", "be", "to", "of", "in", "on",
    "at", "for", "and", "or", "with",
    "by", "how", "can", "we", "i", "it",
    "this", "that", "what", "which",
    "should", "could", "would", "design",
    "develop", "create", "build", "make"
}


def extract_problem_phrases(problem, max_phrases=16):

    problem = str(problem).strip()

    if not problem:
        return []

    phrases = []
    seen = set()

    def add_phrase(text):

        text = text.strip(" ,.;:?!")
        words = text.split()

        if not 2 <= len(words) <= 7:
            return

        if len(text) > 120:
            return

        meaningful = [
            word for word in words
            if word.casefold() not in STOPWORDS
        ]

        if len(meaningful) < 2:
            return

        key = text.casefold()

        if key not in seen:
            seen.add(key)
            phrases.append(text)

    clauses = re.split(
        r"[,;.!?]+|\b(?:using|without|while|through|with|by)\b",
        problem,
        flags=re.IGNORECASE
    )

    for clause in clauses:
        add_phrase(clause)

    words = re.findall(
        r"\b[\w-]+\b",
        problem
    )

    # Extract meaningful overlapping phrases.
    for size in (3, 2, 4):

        for i in range(len(words) - size + 1):

            window = words[i:i + size]

            if window[0].casefold() in STOPWORDS:
                continue

            if window[-1].casefold() in STOPWORDS:
                continue

            add_phrase(" ".join(window))

            if len(phrases) >= max_phrases:
                return phrases[:max_phrases]

    return phrases[:max_phrases]


def encode(texts):

    engine.load_engine()

    return np.asarray(
        engine._model.encode(
            texts,
            batch_size=16,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False
        ),
        dtype=np.float32
    )


def explain_mechanisms(
    problem,
    mechanisms,
    max_matches=3
):

    if not isinstance(problem, str) or not problem.strip():
        raise ValueError("Problem cannot be empty")

    if not 1 <= max_matches <= 5:
        raise ValueError("Invalid max_matches")

    if not mechanisms:
        return []

    phrases = extract_problem_phrases(problem)

    if not phrases:
        return [
            {
                **item,
                "explainability": {
                    "status": "insufficient_phrases",
                    "matched_phrases": []
                }
            }
            for item in mechanisms
        ]

    mechanism_texts = [
        str(item.get("mechanism_name", ""))
        + ". "
        + str(item.get("working_principle", ""))
        for item in mechanisms
    ]

    with _lock:

        vectors = encode(
            [problem] + phrases + mechanism_texts
        )

        problem_vector = vectors[0]

        phrase_vectors = vectors[
            1:1 + len(phrases)
        ]

        mechanism_vectors = vectors[
            1 + len(phrases):
        ]

        phrase_scores = (
            phrase_vectors @ mechanism_vectors.T
        )

        full_scores = (
            mechanism_vectors @ problem_vector
        )

        # Remove each phrase from the original problem.
        # Compare the resulting semantic similarity.
        reduced_problems = []

        for phrase in phrases:

            pattern = (
                r"\b"
                + re.escape(phrase).replace(
                    r"\ ", r"\s+"
                )
                + r"\b"
            )

            reduced = re.sub(
                pattern,
                " ",
                problem,
                count=1,
                flags=re.IGNORECASE
            )

            reduced = re.sub(
                r"\s+", " ", reduced
            ).strip()

            valid = (
                reduced.casefold()
                != problem.strip().casefold()
                and bool(re.search(r"\w", reduced))
            )

            reduced_problems.append(
                reduced if valid else None
            )

        valid_indices = [
            i for i, text in enumerate(reduced_problems)
            if text is not None
        ]

        sensitivity = {}

        if valid_indices:

            reduced_vectors = encode([
                reduced_problems[i]
                for i in valid_indices
            ])

            reduced_scores = (
                reduced_vectors @ mechanism_vectors.T
            )

            for pos, phrase_index in enumerate(
                valid_indices
            ):

                sensitivity[phrase_index] = (
                    full_scores - reduced_scores[pos]
                )

    explained = []

    for j, item in enumerate(mechanisms):

        order = np.argsort(
            -phrase_scores[:, j],
            kind="stable"
        )

        matches = []
        selected_words = []

        for i in order:

            i = int(i)

            phrase = phrases[i]

            score = float(np.clip(
                phrase_scores[i, j], -1, 1
            ))

            if score < 0.30:
                continue

            words = set(
                phrase.casefold().split()
            )

            # Avoid displaying near-duplicate phrases.
            if any(
                len(words & previous)
                / max(len(words | previous), 1)
                >= 0.60
                for previous in selected_words
            ):
                continue

            selected_words.append(words)

            delta = None

            if i in sensitivity:
                delta = round(
                    float(sensitivity[i][j]), 4
                )

            matches.append({
                "phrase": phrase,
                "semantic_similarity": round(
                    score, 4
                ),
                "removal_sensitivity": delta
            })

            if len(matches) >= max_matches:
                break

        explanation = {
            "status": (
                "matches_found"
                if matches
                else "no_match_above_threshold"
            ),
            "method": (
                "phrase_embedding_cosine_and_removal_sensitivity"
            ),
            "full_problem_similarity": round(
                float(np.clip(
                    full_scores[j], -1, 1
                )),
                4
            ),
            "phrases_evaluated": len(phrases),
            "matched_phrases": matches,
            "scientifically_verified": False,
            "disclaimer": (
                "Semantic associations and phrase-removal "
                "sensitivity are experimental model signals. "
                "They do not establish causality, scientific "
                "validity or mechanism feasibility."
            )
        }

        explained.append({
            **item,
            "explainability": explanation
        })

    return explained
