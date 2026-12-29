from .keyword_search import BM25SearchEngine
from .rank_fusion import reciprocal_rank_fusion
from .search_comparison import documents
from .vectorized_search import indexed_documents, search


def hybrid_search(
    query: str,
    top_k: int = 3,
    candidate_k: int = 10
) -> list[tuple[str, float]]:
    # Step 1: BM25 candidates
    bm25_engine = BM25SearchEngine(documents)
    bm25_results = bm25_engine.search(query, top_k=candidate_k)

    # Step 2: semantic candidates
    document_embeddings = indexed_documents(documents)
    # -1.0 is the lowest cosine similarity, so nothing is filtered out
    semantic_results = search(
        query, documents, document_embeddings,
        top_k=candidate_k, min_similarity=-1.0
    )

    # Step 3: keep only the documents, in ranked order
    bm25_ranking = [document for document, _ in bm25_results]
    semantic_ranking = [document for document, _ in semantic_results]

    # Step 4: fuse both rankings
    fused_results = reciprocal_rank_fusion([bm25_ranking, semantic_ranking])

    # Step 5: best top_k
    return fused_results[:top_k]
