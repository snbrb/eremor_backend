import pytest

from src.features.search_engine.evaluation import (
    hit_at_k,
    mean_hit_rate,
    mean_precision_at_k,
    mean_recall_at_k,
    mean_reciprocal_rank,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
    rejection_rate,
)

SINGLE = [hit_at_k, reciprocal_rank, precision_at_k, recall_at_k]
MEANS = [mean_hit_rate, mean_reciprocal_rank, mean_precision_at_k, mean_recall_at_k]


# Expected values are in the order: hit, reciprocal rank, precision, recall
@pytest.mark.parametrize("retrieved, relevant, expected", [
    (["A", "B", "C"], ["A"], [1, 1.0, 1 / 3, 1.0]),            # ranked first
    (["B", "A", "C"], ["A"], [1, 0.5, 1 / 3, 1.0]),            # ranked second
    (["B", "C", "D", "A"], ["A"], [0, 0.0, 0.0, 0.0]),         # outside k
    (["B", "C", "D"], ["A"], [0, 0.0, 0.0, 0.0]),              # nothing relevant
    (["A", "X", "B"], ["A", "B", "C"], [1, 1.0, 2 / 3, 2 / 3]),  # several relevant
    (["A", "A", "A"], ["A", "B"], [1, 1.0, 1 / 3, 0.5]),       # duplicates count once
    ([], ["A"], [0, 0.0, 0.0, 0.0]),                           # no results
])
def test_single_query_metrics(retrieved, relevant, expected):
    assert [metric(retrieved, relevant, 3) for metric in SINGLE] == pytest.approx(expected)


def test_means_average_the_single_query_metrics():
    retrieved = [["A", "B"], ["B", "A"], ["C", "D"]]
    relevant = [["A"], ["A"], ["A"]]

    assert mean_hit_rate(retrieved, relevant, 2) == pytest.approx(2 / 3)
    assert mean_reciprocal_rank(retrieved, relevant, 2) == pytest.approx(0.5)
    assert mean_precision_at_k(retrieved, relevant, 2) == pytest.approx(1 / 3)
    assert mean_recall_at_k(retrieved, relevant, 2) == pytest.approx(2 / 3)


@pytest.mark.parametrize("metric", MEANS)
def test_empty_collection_scores_zero(metric):
    assert metric([], [], 3) == 0.0


@pytest.mark.parametrize("k", [0, -1])
@pytest.mark.parametrize("metric", SINGLE)
def test_single_metric_rejects_invalid_k(metric, k):
    with pytest.raises(ValueError):
        metric(["A"], ["A"], k)


@pytest.mark.parametrize("k", [0, -1])
@pytest.mark.parametrize("metric", MEANS)
def test_mean_metric_rejects_invalid_k_even_when_empty(metric, k):
    with pytest.raises(ValueError):
        metric([], [], k)


@pytest.mark.parametrize("metric", MEANS)
def test_mismatched_lengths_are_rejected(metric):
    with pytest.raises(ValueError):
        metric([["A"]], [], 3)


@pytest.mark.parametrize("retrieved_results, expected", [
    ([[], []], 1.0),             # everything rejected
    ([["A"], ["B"]], 0.0),       # nothing rejected
    ([[], ["A"], [], []], 0.75),
    ([], 0.0),                   # no unanswerable queries
])
def test_rejection_rate(retrieved_results, expected):
    assert rejection_rate(retrieved_results) == expected
