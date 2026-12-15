
def precision_at_k(
    retrieved_ids: list[str],
    relevant_ids: list[str],
    k: int = 5,
) -> float:
    """Calculate the proportion of top-k results that are relevant."""
    if k <= 0:
        raise ValueError("k must be greater than zero.")

    relevant = set(relevant_ids)
    top_k = retrieved_ids[:k]

    if not top_k:
        return 0.0

    hits = sum(1 for log_id in top_k if log_id in relevant)

    return hits / k


def recall_at_k(
    retrieved_ids: list[str],
    relevant_ids: list[str],
    k: int = 5,
) -> float:
    """Calculate the proportion of relevant logs found in top-k."""
    if k <= 0:
        raise ValueError("k must be greater than zero.")

    relevant = set(relevant_ids)

    if not relevant:
        raise ValueError("relevant_ids cannot be empty for Recall@K.")

    top_k = retrieved_ids[:k]
    hits = sum(1 for log_id in top_k if log_id in relevant)

    return hits / len(relevant)


def mean_reciprocal_rank(
    retrieved_ids: list[str],
    relevant_ids: list[str],
) -> float:
    """Calculate the reciprocal rank of the first relevant result."""
    relevant = set(relevant_ids)

    if not relevant:
        raise ValueError("relevant_ids cannot be empty for MRR.")

    for rank, log_id in enumerate(retrieved_ids, start=1):
        if log_id in relevant:
            return 1.0 / rank

    return 0.0
