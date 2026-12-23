import hashlib

from langchain_core.documents import Document

from .ingestion import split_documents, load_documents
from .chroma_store import create_store


def generate_hash(content: str) -> str:
    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()


def create_knowledge_base():
    vector_store = create_store()

    docs = load_documents()
    chunks = split_documents(docs)

    # Safety check to prevent accidental deletion
    if not chunks:
        raise ValueError("No document chunks found")

    # 1. Generate deterministic IDs for current chunks
    chunks_by_id: dict[str, Document] = {}

    for chunk in chunks:
        source = chunk.metadata["source"]
        content = chunk.page_content

        chunk_id = generate_hash(f"{source}\n{content}")

        chunks_by_id[chunk_id] = chunk

    # 2. Retrieve existing IDs from Chroma
    existing_ids = set(vector_store.get()["ids"])

    # 3. Get current IDs from our knowledge files
    current_ids = set(chunks_by_id.keys())

    # 4. Calculate differences
    ids_to_add = current_ids - existing_ids
    ids_to_delete = existing_ids - current_ids
    ids_to_keep = current_ids & existing_ids

    # 5. Index new chunks
    if ids_to_add:
        new_ids = list(ids_to_add)

        new_chunks = [
            chunks_by_id[chunk_id]
            for chunk_id in new_ids
        ]

        vector_store.add_documents(
            documents=new_chunks,
            ids=new_ids
        )

    # 6. Delete outdated chunks
    if ids_to_delete:
        vector_store.delete(ids=list(ids_to_delete))

    # 7. Print indexing summary
    print(f"Added:   {len(ids_to_add)}")
    print(f"Deleted: {len(ids_to_delete)}")
    print(f"Kept:    {len(ids_to_keep)}")
    print(f"Total:   {len(current_ids)}")



def test_set():
    a = {  1,2,4}
    b = {3,2,4}

    print(a & b )

if __name__ == "__main__":
    test_set()