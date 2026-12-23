from langchain_chroma import Chroma
from .embedding_adapter import EremorEmbeddings

def create_store() -> Chroma:
    return Chroma(
        collection_name="eremor_ba",
        embedding_function=EremorEmbeddings(),
        persist_directory="./data/chroma"

    )


def search_query( query: str, top_k: int = 5, max_distance: float = 1.0):
    vector_store = create_store()
    results = vector_store.similarity_search_with_score(
            query= query,
            k=top_k,
        )
    retrieve_result =  [(doc, score) for doc, score in results if score <= max_distance]

    for result in retrieve_result:
        print("\n Result 2:\n\n")
        print(result)
        print("\n\n")


search_query("Can i call api ", top_k=3)