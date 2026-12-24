from ...rag.chroma_store import create_store

vector_store = create_store()


def get_rules(source: str) -> str:
    result = vector_store.get(
            where={"source": source},
            include=["documents"]
        )
    
    documents = result["documents"]
    
    if not documents:
        raise ValueError(f"No rules found for {source}")

    return "\n\n".join(documents)

if __name__ == "__main__":
    rules = get_rules("architecture.md")
    print(rules)