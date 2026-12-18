from eremor_backend.features.search_engine.embeddings import get_embeddings
from eremor_backend.utils import dot_product
import numpy as np

#data for testing the semantic search functionality
documents = [
    "How to reset your password",
    "How to create a new user account",
    "Introduction to Python programming",
    "How to recover your login credentials",
    "Best recipes for cooking chicken",
    "Understanding React state management",
    "How to enable two-factor authentication",
    "Getting started with FastAPI",
    "How to change your account password",
    "Introduction to machine learning"
]


def indexed_documents(documents: list[str]):
    #get embeddings for the documents
    embeddings = get_embeddings(documents)
    return np.array(embeddings, dtype=np.float32)


def search(query: str, 
           documents: list[str],
           document_embeddings: np.ndarray,
           top_k: int = 3,  
           min_similarity: float = 0.2):
    
    query_embedding = get_embeddings([query])[0]
    
    scores = document_embeddings @ query_embedding  #dot_product(query_embedding, emb)
    
    print(np.shape(scores))

    similarities = [(doc, score) for doc, score in zip(documents, scores) if score >= min_similarity]
    similarities.sort(key=lambda x: x[1], reverse=True)
    return similarities[:top_k]


def main():
     #index the documents
    indexed_docs = indexed_documents(documents)
    
    #test the semantic search functionality with a sample query
    query = "i am hungry"

    queries = [
        "i am hungry",
    ]

    for query in queries:
        results = search(query, documents, indexed_docs)
        print(query)
        print(results)  

if __name__ == "__main__":
    main()