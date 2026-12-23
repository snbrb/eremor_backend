from langchain_core.embeddings import Embeddings
from ..search_engine.embeddings import get_embeddings
from ..search_engine.vectorized_search import search

class EremorEmbeddings(Embeddings):

    def embed_documents(
        self, texts: list[str]
    ) -> list[list[float]]:
        return get_embeddings(texts)
        

    def embed_query(
        self, text: str
    ) -> list[float]:
        return get_embeddings([text])[0]