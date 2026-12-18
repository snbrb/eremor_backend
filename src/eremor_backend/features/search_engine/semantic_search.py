#from followed by file name import then method or class name
from eremor_backend.features.search_engine.embeddings import get_embeddings
from eremor_backend.utils import cosine_similarity, magnitude, normalize, dot_product, euclidean_distance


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
#index the documents and their embeddings for semantic search
#save the indexed documents in memory for testing purposes
def index_documents(documents: list[str]):
    #get embeddings for the documents
    embeddings = get_embeddings(documents)
    #store the documents and their corresponding embeddings in memory.
    #big O for the document and embedding indexing is O(n) where n is the number of documents
    #it does not depend on the length of the documents or the size of the embeddings, as we are simply storing them in a list of tuples.
    indexed_docs = list(zip(documents, embeddings))
    return indexed_docs


def search(query: str, indexed_docs: list[tuple[str, list[float]]], top_k: int = 3,  min_similarity: float = 0.2):
    #get embedding for the query
    #get_embeddings returns a list of embeddings, so we take the first element to 
    #get the embedding for the query
    query_embedding = get_embeddings([query])[0]

    #iterate through the indexed documents and compute the cosine 
    #similarity between the query embedding and each document embedding
    similarities = []
    for doc, emb in indexed_docs:
        #normalize the document embedding
        similarity = dot_product(query_embedding, emb)
        if similarity >= min_similarity:
            similarities.append((doc, similarity))

    similarities.sort(key=lambda x: x[1], reverse=True)
    top_results = similarities[:top_k]
    return similarities[:top_k]

   


def main():
     #index the documents
    indexed_docs = index_documents(documents)
    
    #test the semantic search functionality with a sample query
    query = "How to reset my password"
    top_results =   search(query, indexed_docs)

    # print("Top Results:")
    # for doc, similarity in top_results:
    #     print(f"Document: {doc}, Similarity: {similarity}")

        
    queries = [
        "I forgot my password",
        "How can I learn backend development?",
        "What should I cook for dinner?"
    ]

    for query in queries:
        results = search(query, indexed_docs)
        print(query)
        print(results)



if __name__ == "__main__":
    main()