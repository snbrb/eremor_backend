from .keyword_search import BM25SearchEngine
from .vectorized_search import indexed_documents, search
from .embeddings import get_embeddings
from ...utils import display_messages
documents = [
    "ARCH-001: Components must not call APIs directly.",
    "ARCH-002: Never log sensitive information.",
    "ARCH-003: Avoid using the any type in TypeScript.",
    "How to reset your password",
    "How to recover your login credentials",
    "React components should not contain business logic.",
    "Introduction to Python programming",
    "Best recipes for cooking chicken"
]

queries = [
    "ARCH-002",                                    # Exact identifier
    "TypeScript any",                              # Technical terminology
    "I forgot my password",                        # Natural language
    "Where should application logic reside?",      # Semantic meaning
    "What should I cook for dinner?"               # Semantic meaning
]


def main():
    # Index once per engine, then reuse for every query
    bm25_engine = BM25SearchEngine(documents)
    document_embeddings = indexed_documents(documents)

    for query in queries:
        bm25_results = bm25_engine.search(query, top_k=3)
        # -1.0 is the lowest cosine similarity, so nothing is filtered out
        semantic_results = search(
            query, documents, document_embeddings, top_k=3, min_similarity=-1.0
        )

        print(f"\nQuery: {query}")

        for engine, results in [("BM25", bm25_results), ("Semantic", semantic_results)]:
            print(f"  {engine}")

            if not results:
                print("    no matches")

            for rank, (document, score) in enumerate(results, start=1):
                print(f"    {rank}. {score:.4f}  {document}")


if __name__ == "__main__":
    main()
