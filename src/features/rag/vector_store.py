from langchain_core.vectorstores import InMemoryVectorStore
from .embedding_adapter import EremorEmbeddings
from .ingestion import split_documents,load_documents

embeddings = EremorEmbeddings()


vector_store = InMemoryVectorStore(
    embedding=embeddings
)

documents = load_documents()
chunks = split_documents(documents=documents)
vector_store.add_documents(documents=chunks)

results = vector_store.similarity_search(
    query="Can I call an API directly from React?",
    k=3
)

print(results)

for result in results:
    print("\n Result:\n\n")
    print(result.page_content)
    print("\n\n")


results = vector_store.similarity_search_with_score(
    query="Can I call an API directly from React?",
    k=3
)



for result in results:
    print("\n Result 2:\n\n")
    print(result)
    print("\n\n")



retriever = vector_store.as_retriever(
    search_kwargs={"k": 3}
)

results = retriever.invoke(
    "Can I call an API directly from React?"
)

print("\n\n")

for result in results:
    print("\n Result 3:\n\n")
    print(result)
    print("\n\n")
