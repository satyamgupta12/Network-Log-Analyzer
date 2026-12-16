
import pytest

from log_analyzer.evaluation import (
    precision_at_k,
    recall_at_k,
    mean_reciprocal_rank,
)


def test_precision_at_k():
    retrieved = ["A", "B", "C", "D"]
    relevant = ["A", "C"]

    assert precision_at_k(retrieved, relevant, k=4) == 0.5


def test_recall_at_k():
    retrieved = ["A", "B", "C"]
    relevant = ["A", "C", "D"]

    assert recall_at_k(retrieved, relevant, k=3) == pytest.approx(2 / 3)


def test_mean_reciprocal_rank():
    retrieved = ["A", "B", "C"]
    relevant = ["B", "C"]

    assert mean_reciprocal_rank(retrieved, relevant) == 0.5


def test_metrics_when_no_relevant_results_are_retrieved():
    retrieved = ["A", "B"]
    relevant = ["C"]

    assert precision_at_k(retrieved, relevant, k=2) == 0.0
    assert recall_at_k(retrieved, relevant, k=2) == 0.0
    assert mean_reciprocal_rank(retrieved, relevant) == 0.0


def test_recall_rejects_empty_relevant_ids():
    with pytest.raises(ValueError):
        recall_at_k(["A", "B"], [], k=2)


def test_metrics_reject_invalid_k():
    with pytest.raises(ValueError):
        precision_at_k(["A"], ["A"], k=0)

    with pytest.raises(ValueError):
        recall_at_k(["A"], ["A"], k=0)

def test_recall_with_duplicate_ids():
    retrieved = ["A", "A", "B"]
    relevant = ["A", "B"]

    result = recall_at_k(retrieved, relevant, k=3)

    assert result == 1.0


def test_precision_with_duplicate_ids():
    retrieved = ["A", "A", "B"]
    relevant = ["A", "B"]

    result = precision_at_k(retrieved, relevant, k=3)

    assert result == 2 / 3
