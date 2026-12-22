from ..search_engine.semantic_search import retrieve,index_documents
from .rules import architecture_rules


def retrieve_knowledge_base() -> str:

    doc_embeddings = index_documents(architecture_rules)
    question = "Can I call an API directly from a React component?"
    results = retrieve(query=question, indexed_docs=doc_embeddings)

    context = "\n".join(doc for doc, score in results)
    return context