"""
Compare BM25, semantic, hybrid (RRF) and hybrid + cross-encoder retrieval.

Run from the project root:
    uv run python -m src.features.search_engine.evaluate_search

Heavy modules are imported inside initialize(), because importing them loads
the models and builds the indexes, and we want to time that separately.
"""

import importlib
import time
from collections.abc import Callable

import numpy as np
from rich.console import Console
from rich.table import Table

from .evaluation import (
    mean_hit_rate,
    mean_precision_at_k,
    mean_recall_at_k,
    mean_reciprocal_rank,
    recall_at_k,
    rejection_rate,
)

Results = list[tuple[str, float]]
Strategy = Callable[[str, int], Results]

K_VALUES: list[int] = [1, 3, 5]
MAX_K: int = max(K_VALUES)
RERANK_CANDIDATES: int = 8  # hybrid results handed to the cross-encoder
THRESHOLDS: list[float | None] = [None, -12.0, -10.0, -5.0, 0.0]
LATENCY_REPEATS: int = 10
RERANKED: str = "Hybrid + rerank"

console = Console()


def timed_import(module: str):
    """Import a module of this package and return it with the seconds taken."""
    start = time.perf_counter()
    imported = importlib.import_module(f".{module}", __package__)
    return imported, time.perf_counter() - start


def initialize() -> tuple[dict[str, Strategy], list, list[str], list[tuple[str, float]]]:
    """Load both models once, build both indexes once, and define the strategies."""
    _, embedding_seconds = timed_import("embeddings")
    # Imports libraries only, so that the next timing is just the indexing
    dataset, _ = timed_import("evaluation_dataset")
    # Importing hybrid_search builds the BM25 index and document embeddings
    hybrid, index_seconds = timed_import("hybrid_search")
    reranker, reranker_seconds = timed_import("reranker")

    def bm25(query: str, top_k: int) -> Results:
        return hybrid.bm25_engine.search(query, top_k=top_k)

    def semantic(query: str, top_k: int) -> Results:
        # -1.0 is the lowest cosine similarity, so nothing is filtered out
        return hybrid.search(
            query, hybrid.documents, hybrid.document_embeddings,
            top_k=top_k, min_similarity=-1.0
        )

    def hybrid_rrf(query: str, top_k: int) -> Results:
        return hybrid.hybrid_search(query, top_k=top_k)

    def hybrid_reranked(query: str, top_k: int) -> Results:
        candidates = [document for document, _ in hybrid_rrf(query, RERANK_CANDIDATES)]
        # No threshold here; thresholds are compared separately
        return reranker.rerank(query, candidates, top_k=top_k, min_score=float("-inf"))

    strategies: dict[str, Strategy] = {
        "BM25": bm25,
        "Semantic": semantic,
        "Hybrid RRF": hybrid_rrf,
        RERANKED: hybrid_reranked,
    }
    init_times = [
        ("Embedding model load (includes library imports)", embedding_seconds),
        ("BM25 index + document embeddings", index_seconds),
        ("Cross-encoder load", reranker_seconds),
    ]
    return strategies, dataset.evaluation_cases, hybrid.documents, init_times


def names(results: Results) -> list[str]:
    return [document for document, _ in results]


def measure_latency(strategy: Strategy, queries: list[str]) -> list[float]:
    """Return one latency in milliseconds per query per repeat."""
    # Warm-up: the first calls pay one-off costs that later calls do not
    for query in queries:
        strategy(query, MAX_K)

    latencies: list[float] = []
    for _ in range(LATENCY_REPEATS):
        for query in queries:
            start = time.perf_counter()
            strategy(query, MAX_K)
            latencies.append((time.perf_counter() - start) * 1000)

    return latencies


def new_table(title: str, columns: list[str]) -> Table:
    table = Table(title=title, title_style="bold cyan", title_justify="left", show_lines=True)
    for column in columns:
        table.add_column(column, overflow="fold")
    return table


def show_overall(runs: dict[str, list[Results]], cases: list) -> None:
    answerable = [i for i, case in enumerate(cases) if case.relevant]
    unanswerable = [i for i, case in enumerate(cases) if not case.relevant]
    relevant = [cases[i].relevant for i in answerable]

    table = new_table(
        f"Overall comparison ({len(answerable)} answerable queries, no thresholds)",
        ["Strategy", "K", "Hit rate", "MRR", "Precision", "Recall"],
    )
    for name, results in runs.items():
        retrieved = [names(results[i]) for i in answerable]
        for k in K_VALUES:
            metrics = [mean_hit_rate, mean_reciprocal_rank, mean_precision_at_k, mean_recall_at_k]
            table.add_row(name, str(k), *[f"{m(retrieved, relevant, k):.3f}" for m in metrics])
    console.print(table)

    table = new_table(
        f"Unanswerable queries ({len(unanswerable)}, no thresholds)",
        ["Strategy", "Rejection rate"],
    )
    for name, results in runs.items():
        table.add_row(name, f"{rejection_rate([names(results[i]) for i in unanswerable]):.0%}")
    console.print(table)


def show_per_query(runs: dict[str, list[Results]], cases: list, labels: dict[str, str]) -> None:
    legend = new_table("Document legend", ["ID", "Document"])
    for document, label in labels.items():
        legend.add_row(label, document)
    console.print(legend)

    table = new_table(
        "Per-query top 3 (* marks a relevant document)",
        ["Query", "Category", "Expected", *runs],
    )
    for i, case in enumerate(cases):
        cells = [
            " ".join(
                labels[document] + ("*" if document in case.relevant else "")
                for document in names(results[i][:3])
            ) or "none"
            for results in runs.values()
        ]
        expected = " ".join(labels[document] for document in case.relevant) or "none"
        table.add_row(case.query, case.category, expected, *cells)
    console.print(table)


def format_results(results: Results) -> str:
    return "\n".join(f"{score:8.4f}  {document}" for document, score in results) or "nothing"


def show_failures(runs: dict[str, list[Results]], cases: list) -> None:
    """Answerable: the first result is wrong, or the top 3 miss a relevant document."""
    table = new_table(
        "Failed answerable queries (rank 1 not relevant, or Recall@3 below 1)",
        ["Strategy", "Query", "Expected", "Retrieved top 3 with scores"],
    )
    accepted = new_table(
        "Unanswerable queries that still returned results (top result only)",
        ["Strategy", "Query", "Expected", "Retrieved with score"],
    )
    for name, results in runs.items():
        for case, result in zip(cases, results):
            retrieved = names(result)
            if not case.relevant:
                if result:
                    accepted.add_row(name, case.query, "nothing", format_results(result[:1]))
            elif (not retrieved or retrieved[0] not in case.relevant
                    or recall_at_k(retrieved, case.relevant, 3) < 1):
                table.add_row(
                    name, case.query, "\n".join(case.relevant), format_results(result[:3])
                )
    console.print(table)
    console.print(accepted)


def show_thresholds(ranked: list[Results], cases: list) -> None:
    """Filter the full reranked lists, so the cross-encoder does not run again."""
    table = new_table(
        "Cross-encoder threshold comparison (@3)",
        ["Min score", "Hit rate", "Precision", "Recall", "MRR",
         "Answerable abstention", "Unanswerable rejection"],
    )
    for threshold in THRESHOLDS:
        answerable: list[list[str]] = []
        relevant: list[list[str]] = []
        unanswerable: list[list[str]] = []

        for case, result in zip(cases, ranked):
            kept = [
                document for document, score in result
                if threshold is None or score >= threshold
            ]
            if case.relevant:
                answerable.append(kept)
                relevant.append(case.relevant)
            else:
                unanswerable.append(kept)

        metrics = [mean_hit_rate, mean_precision_at_k, mean_recall_at_k, mean_reciprocal_rank]
        table.add_row(
            "none" if threshold is None else str(threshold),
            *[f"{m(answerable, relevant, 3):.3f}" for m in metrics],
            f"{rejection_rate(answerable):.0%}",
            f"{rejection_rate(unanswerable):.0%}",
        )
    console.print(table)
    console.print(
        "Cross-encoder scores are not calibrated probabilities. These rows show "
        "trade-offs; this dataset is too small to choose a production threshold."
    )


def show_latency(strategies: dict[str, Strategy], queries: list[str],
                 init_times: list[tuple[str, float]]) -> None:
    table = new_table("Initialization and indexing (one-off)", ["Step", "Seconds"])
    for step, seconds in init_times:
        table.add_row(step, f"{seconds:.2f}")
    console.print(table)

    table = new_table(
        f"Query latency in ms ({len(queries) * LATENCY_REPEATS} calls each, after warm-up)",
        ["Strategy", "Mean", "Median", "P95"],
    )
    for name, strategy in strategies.items():
        latencies = measure_latency(strategy, queries)
        table.add_row(
            name,
            f"{np.mean(latencies):.3f}",
            f"{np.median(latencies):.3f}",
            f"{np.percentile(latencies, 95):.3f}",
        )
    console.print(table)
    console.print(
        "Latency on a tiny corpus on one machine is illustrative, "
        "not a production benchmark."
    )


def main() -> None:
    strategies, cases, documents, init_times = initialize()

    # Retrieve once at the largest K; smaller K values are slices of it
    runs: dict[str, list[Results]] = {
        name: [strategy(case.query, MAX_K) for case in cases]
        for name, strategy in strategies.items()
    }
    # Every candidate, reranked, for the threshold experiments
    ranked = [strategies[RERANKED](case.query, RERANK_CANDIDATES) for case in cases]
    labels = {document: f"D{number}" for number, document in enumerate(documents, start=1)}

    show_overall(runs, cases)
    show_per_query(runs, cases, labels)
    show_failures(runs, cases)
    show_thresholds(ranked, cases)
    show_latency(strategies, [case.query for case in cases], init_times)


if __name__ == "__main__":
    main()
