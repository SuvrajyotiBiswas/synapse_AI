
from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import integrated_mechanism_retrieval as engine


def ndcg_at_k(labels, k=5):
    labels = np.asarray(labels, dtype=float)[:k]

    if len(labels) == 0:
        return 0.0

    discounts = np.log2(np.arange(2, len(labels) + 2))
    dcg = np.sum((2 ** labels - 1) / discounts)

    ideal = np.sort(labels)[::-1]
    idcg = np.sum((2 ** ideal - 1) / discounts)

    return float(dcg / idcg) if idcg > 0 else 0.0


def normalize(text):
    return " ".join(str(text).lower().split())


def main():
    review_path = (
        ROOT / "data" / "processed"
        / "retrieval_quality_review.csv"
    )

    reviews = pd.read_csv(
        review_path, dtype=str
    ).fillna("")

    reviews = reviews[
        reviews["review_status"].str.lower() == "reviewed"
    ].copy()

    reviews["label"] = pd.to_numeric(
        reviews["verified_label"],
        errors="raise"
    ).astype(int)

    if not reviews["label"].isin([0, 1, 2]).all():
        raise ValueError("Invalid relevance labels")

    engine.load_engine()
    classifier = engine.load_classifier()

    names = {
        normalize(name): i
        for i, name in enumerate(
            engine._metadata["mechanism_name"]
        )
    }

    weights = {
        "Cosine": 0.0,
        "Hybrid 10%": 0.1,
        "Hybrid 20%": 0.2,
        "Hybrid 60%": 0.6,
        "Classifier only": 1.0
    }

    records = []

    for problem, group in reviews.groupby("problem"):
        query_vector = engine._model.encode(
            [problem],
            normalize_embeddings=True,
            convert_to_numpy=True
        )[0]

        indices = []
        labels = []

        for _, row in group.iterrows():
            key = normalize(row["mechanism"])

            if key not in names:
                raise ValueError(
                    f"Mechanism not found: {row['mechanism']}"
                )

            indices.append(names[key])
            labels.append(int(row["label"]))

        indices = np.asarray(indices)
        labels = np.asarray(labels)

        mechanism_vectors = engine._embeddings[indices]
        problem_vectors = np.repeat(
            query_vector[None, :],
            len(indices),
            axis=0
        )

        cosine = mechanism_vectors @ query_vector

        features = np.hstack([
            np.abs(problem_vectors - mechanism_vectors),
            problem_vectors * mechanism_vectors,
            cosine[:, None]
        ])

        probabilities = classifier.predict_proba(features)
        classes = list(classifier.classes_)

        relevance = (
            0.5 * probabilities[:, classes.index(1)]
            + probabilities[:, classes.index(2)]
        )

        semantic = np.clip((cosine + 1) / 2, 0, 1)

        for method, weight in weights.items():
            scores = (
                (1 - weight) * semantic
                + weight * relevance
            )

            order = np.argsort(
                -scores, kind="stable"
            )

            ranked_labels = labels[order]

            records.append({
                "problem": problem,
                "method": method,
                "ndcg_at_5": ndcg_at_k(
                    ranked_labels, 5
                ),
                "strongly_relevant_at_1": int(
                    ranked_labels[0] == 2
                )
            })

    results = pd.DataFrame(records)

    summary = (
        results.groupby("method")
        .agg(
            mean_ndcg_at_5=("ndcg_at_5", "mean"),
            strong_at_1_rate=("strongly_relevant_at_1", "mean"),
            problems=("problem", "nunique")
        )
        .sort_values(
            "mean_ndcg_at_5", ascending=False
        )
    )

    print("\nSYNAPSE REVIEWED-CANDIDATE RANKING EVALUATION")
    print("=" * 65)
    print("\n", summary.round(4).to_string())

    print("\nPer-problem NDCG@5:")
    print(
        results.pivot(
            index="problem",
            columns="method",
            values="ndcg_at_5"
        ).round(4).to_string()
    )

    print(
        "\nNOTE: Metrics cover only five reviewed "
        "candidates per problem, not all 60 mechanisms."
    )


if __name__ == "__main__":
    main()
