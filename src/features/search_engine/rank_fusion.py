def reciprocal_rank_fusion(
    rankings: list[list[str]],
    k: int = 60
) -> list[tuple[str, float]]:
    scores: dict[str, float] = {}

    for ranking in rankings:
        for rank, document in enumerate(ranking, start=1):
            score = 1 / (k + rank)
            scores[document] = scores.get(document, 0.0) + score

    results = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return results


def main():
    rankings = [
        ["A", "B", "D"],  # BM25
        ["B", "C", "A"]   # Semantic search
    ]

    print(reciprocal_rank_fusion(rankings))


if __name__ == "__main__":
    main()
