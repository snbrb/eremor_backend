import numpy as np
from sentence_transformers import CrossEncoder
from .hybrid_search import hybrid_search,queries


model: CrossEncoder = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L6-v2"
)


def rerank(
    query: str,
    documents: list[str],
    top_k: int = 3,
    min_score: float = -10.0
) -> list[tuple[str, float]]:
    if not documents or top_k <= 0:
        return []
    # Step 1: query-document pairs
    pairs: list[tuple[str, str]] = [(query, document) for document in documents]

    # Step 2: cross-encoder scores, one per pair
    scores: np.ndarray = model.predict(pairs)

    # Step 3: pair each document with its score
    scored_documents: list[tuple[str, float]] = [
        (document, float(score)) for document, score in zip(documents, scores)
    ]

    # Step 4: highest score first
    sorted_documents: list[tuple[str, float]] = sorted(
        scored_documents, key=lambda x: x[1], reverse=True
    )

    # Step 5: drop documents scoring below min_score
    relevant_documents: list[tuple[str, float]] = [
        (document, score) for document, score in sorted_documents
        if score >= min_score
    ]

    # Step 6: best top_k
    return relevant_documents[:top_k]


def rerank_result():
    for query in queries:
        print(f"\nQuery: {query}")
        result: list[tuple[str, float]] = hybrid_search(query, top_k=8)
        documents: list[str] = []
        for r in result:
            (document, score) = r
            documents.append(document)

        for rank, (document, score) in enumerate(rerank(query, documents, min_score=float("-inf")), start=1):
            print(f"  {rank}. {score:.4f}  {document}")

    

def compare_thresholds():
    # Experimental values, not recommended production defaults
    thresholds: list[float] = [-12.0, -10.0, -5.0, 0.0]

    for query in queries:
        print(f"\nQuery: {query}")

        candidates: list[str] = [
            document for document, _ in hybrid_search(query, top_k=8)
        ]
        # The top 3 without any threshold, to see what each threshold removes
        unfiltered: list[tuple[str, float]] = rerank(
            query, candidates, min_score=float("-inf")
        )

        for threshold in thresholds:
            kept: list[tuple[str, float]] = rerank(
                query, candidates, min_score=threshold
            )
            removed: list[tuple[str, float]] = [
                result for result in unfiltered if result not in kept
            ]

            print(f"  min_score = {threshold}")

            for document, score in kept:
                print(f"    kept     {score:9.4f}  {document}")

            for document, score in removed:
                print(f"    removed  {score:9.4f}  {document}")


if __name__ == "__main__":

    rerank_result()

    print("\n===== Threshold comparison =====")
    compare_thresholds()




# query = "Is it safe to write user secrets to logs?"

# documents = [
#     "How to reset your password",
#     "Never log sensitive information.",
#     "Introduction to Python programming"
# ]

# pairs = [(query, doc) for doc in documents]

# scores = model.predict(pairs)

# print(scores)
# print(scores.shape)