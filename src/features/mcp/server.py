from mcp.server import MCPServer
from ..search_engine.semantic_search import index_documents
from ..langgraph.code_review.knowledge import get_rules
from ..rag.chroma_store import create_store


mcp = MCPServer("Eremor")
vector_store = create_store()




@mcp.tool()
def get_architecture_rules() -> str:
    """Retrieve architecture rules before designing a software solution."""
    rules = get_rules("architecture.md")
    return rules


@mcp.tool()
def get_coding_standards() -> str:
     """rules for security and coding standards"""
     rules = get_rules("security.md")
     return rules



@mcp.tool()
def get_testing_standards() -> str:
     """rules for testing the code"""
     rules = get_rules("testing.md")
     return rules


@mcp.tool()
def search_knowledge_base(query: str, top_k: int = 3) -> str:
    """Search Eremor's engineering documentation for relevant information."""
    vector_store = create_store()
    results = vector_store.similarity_search_with_score(
                query= query,
                k=top_k,
            )
    
    retrieved_results =  [(doc, score) for doc, score in results if score <= 3]

    if not retrieved_results:
        return "No relevant documentation found."

    return "\n\n".join(
        f"Source: {doc.metadata.get('source', 'Unknown')}\n"
        f"Content: {doc.page_content}"
        for doc, score in retrieved_results
    )
    
if __name__ == "__main__":
    mcp.run(transport="stdio")