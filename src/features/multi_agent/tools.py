from langchain_core.tools import tool
from ..search_engine.semantic_search import index_documents
from ..langgraph.code_review.knowledge import get_rules


@tool
def get_architecture_rules() -> str:
    """Retrieve architecture rules before designing a software solution."""
    rules = get_rules("architecture.md")
    return rules


@tool
def get_coding_standards() -> str:
     """rules for security and coding standards"""
     rules = get_rules("security.md")
     return rules



@tool
def get_testing_standards() -> str:
     """rules for testing the code"""
     rules = get_rules("testing.md")
     return rules