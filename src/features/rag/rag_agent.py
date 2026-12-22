from langchain_core.tools import tool
from ..search_engine.semantic_search import retrieve,index_documents
from .rules import architecture_rules
from langchain_core.prompts import ChatPromptTemplate
from  ..langchain.utils.shared import model
from langchain.agents import create_agent


@tool
def search_knowledge_base(question: str) -> str:
    """Search Eremor's architecture rules and engineering documentation."""

    doc_embeddings = index_documents(architecture_rules)
    results = retrieve(
        query=question,
        indexed_docs=doc_embeddings
    )

    return "\n".join(doc for doc, score in results)



agent = create_agent(
    model=model,
    tools=[search_knowledge_base],
    system_prompt=(
        "You are an engineering assistant for Eremor. "
        "Use the knowledge base for all project-specific questions. "
        "Base project-specific answers only on retrieved information. "
        "If information is unavailable, say so. "
        "Include relevant architecture rule IDs. "
        "Answer general questions without retrieval when appropriate."
    )
)

result = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content":"Can I call an API directly from a React component?"
        }
    ]
}, config={"recursion_limit": 20})

print(result["messages"][-1].text)