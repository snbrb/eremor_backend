"""
Retrieval evaluation metrics. Pure Python: no models, APIs or database.

Conventions shared by every function:
    - k must be positive, otherwise ValueError is raised.
    - Only the first k positions of the results are looked at.
    - A mean over an empty collection is 0.0.
    - The mean metrics are for answerable queries only. Queries with no correct
      answer are measured with rejection_rate() instead.
"""

from collections.abc import Callable


def validate_k(k: int) -> None:
    """A top 0 or top -1 has no meaning, so reject it instead of returning 0."""
    if k <= 0:
        raise ValueError("k must be greater than 0")


def hit_at_k(
    retrieved: list[str],
    relevant: list[str],
    k: int = 3
) -> int:
    """
    Check whether one query found at least one relevant document in its top k.

    Business logic:
        A user usually looks only at the first few results, so only the first
        k documents are checked. One relevant document there is enough for a
        "hit". Finding more relevant documents does not raise the score.

    Args:
        retrieved: Documents returned by the search engine, best first.
        relevant: Documents that are correct answers for this query.
        k: How many of the top results to check.

    Returns:
        1 if any of the top k documents is relevant, otherwise 0.
    """
    validate_k(k)

    # 1 if any of the first k retrieved documents is relevant, otherwise 0
    top_documents: list[str] = retrieved[:k]
    is_hit: bool = any(document in relevant for document in top_documents)

    return int(is_hit)


def mean_hit_rate(
    retrieved_results: list[list[str]],
    relevant_results: list[list[str]],
    k: int = 3
) -> float:
    """
    Measure how often the search engine finds a relevant document in its top k.

    Business logic:
        Each query scores 1 (hit) or 0 (miss) using hit_at_k(). The result is
        the number of hits divided by the number of queries. For example,
        2 hits out of 3 queries gives 0.67, which means 67%.

    Args:
        retrieved_results: One list of returned documents for each query.
        relevant_results: One list of correct documents for each query, in the
            same query order as retrieved_results.
        k: How many of the top results to check for each query.

    Returns:
        A number from 0.0 (no query had a hit) to 1.0 (every query had a hit).
        An empty dataset returns 0.0.

    Raises:
        ValueError: If the two lists have different lengths.
    """
    return _mean_metric(hit_at_k, retrieved_results, relevant_results, k)


def _mean_metric(
    metric: Callable[[list[str], list[str], int], float],
    retrieved_results: list[list[str]],
    relevant_results: list[list[str]],
    k: int
) -> float:
    """Average a per-query metric over all queries."""
    validate_k(k)

    # zip() would silently drop the extra queries, so reject unequal lengths
    if len(retrieved_results) != len(relevant_results):
        raise ValueError("retrieved_results and relevant_results must be the same length")

    # No queries to evaluate, and dividing by zero is not allowed
    if not retrieved_results:
        return 0.0

    scores: list[float] = [
        metric(retrieved, relevant, k)
        for retrieved, relevant in zip(retrieved_results, relevant_results)
    ]

    return sum(scores) / len(scores)


def reciprocal_rank(retrieved: list[str], relevant: list[str], k: int = 3) -> float:
    """
    Reward a search engine for putting a correct answer near the top.

    The score is 1 / position of the first relevant document: 1.0 for first
    place, 0.5 for second, 0.33 for third. No relevant document in the top k
    scores 0.0.
    """
    validate_k(k)

    for position, document in enumerate(retrieved[:k], start=1):
        if document in relevant:
            return 1 / position

    return 0.0


def mean_reciprocal_rank(
    retrieved_results: list[list[str]],
    relevant_results: list[list[str]],
    k: int = 3
) -> float:
    """MRR@k: the average reciprocal rank across queries."""
    return _mean_metric(reciprocal_rank, retrieved_results, relevant_results, k)


def precision_at_k(retrieved: list[str], relevant: list[str], k: int = 3) -> float:
    """
    How much of the top k is useful: unique relevant documents found / k.

    A set is used so a document returned twice counts once. The divisor is
    always k, even if fewer results came back, so a query with one relevant
    document can score at most 1 / k.
    """
    validate_k(k)

    found: set[str] = set(retrieved[:k]) & set(relevant)

    return len(found) / k


def mean_precision_at_k(
    retrieved_results: list[list[str]],
    relevant_results: list[list[str]],
    k: int = 3
) -> float:
    """The average Precision@k across queries."""
    return _mean_metric(precision_at_k, retrieved_results, relevant_results, k)


def recall_at_k(retrieved: list[str], relevant: list[str], k: int = 3) -> float:
    """
    How much of what we wanted was found: unique relevant found / all relevant.

    A query with no relevant documents has nothing to find and returns 0.0.
    Such unanswerable queries should not be averaged with answerable ones.
    """
    validate_k(k)

    wanted: set[str] = set(relevant)
    if not wanted:
        return 0.0

    return len(set(retrieved[:k]) & wanted) / len(wanted)


def mean_recall_at_k(
    retrieved_results: list[list[str]],
    relevant_results: list[list[str]],
    k: int = 3
) -> float:
    """The average Recall@k across queries."""
    return _mean_metric(recall_at_k, retrieved_results, relevant_results, k)


def rejection_rate(retrieved_results: list[list[str]]) -> float:
    """
    The share of queries for which the search engine returned nothing.

    For unanswerable queries this is the rejection rate (higher is better).
    For answerable queries it is the abstention rate (lower is better).
    An empty collection returns 0.0.
    """
    if not retrieved_results:
        return 0.0

    rejected: int = sum(1 for retrieved in retrieved_results if not retrieved)

    return rejected / len(retrieved_results)
