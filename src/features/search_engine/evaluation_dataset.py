"""
Ground truth for retrieval evaluation.

The labels were written by hand by reading the documents. They were not taken
from the output of any search engine.
"""

from typing import NamedTuple

from .search_comparison import documents


class EvaluationCase(NamedTuple):
    query: str
    relevant: list[str]  # empty means no document can answer the query
    category: str


EXACT = "Exact identifier"
KEYWORD = "Keyword search"
SEMANTIC = "Semantic search"
MIXED = "Mixed search"
UNANSWERABLE = "Unanswerable"

API_RULE = "ARCH-001: Components must not call APIs directly."
LOGGING_RULE = "ARCH-002: Never log sensitive information."
ANY_RULE = "ARCH-003: Avoid using the any type in TypeScript."
RESET_PASSWORD = "How to reset your password"
RECOVER_LOGIN = "How to recover your login credentials"
BUSINESS_LOGIC = "React components should not contain business logic."
PYTHON_INTRO = "Introduction to Python programming"
CHICKEN = "Best recipes for cooking chicken"

evaluation_cases: list[EvaluationCase] = [
    EvaluationCase("ARCH-001", [API_RULE], EXACT),
    EvaluationCase("ARCH-002", [LOGGING_RULE], EXACT),
    EvaluationCase("TypeScript any", [ANY_RULE], KEYWORD),
    EvaluationCase("API calls in components", [API_RULE], KEYWORD),
    EvaluationCase("I forgot my password", [RESET_PASSWORD, RECOVER_LOGIN], MIXED),
    EvaluationCase("I can't sign in to my account", [RESET_PASSWORD, RECOVER_LOGIN], SEMANTIC),
    EvaluationCase("Where should application logic reside?", [BUSINESS_LOGIC], SEMANTIC),
    EvaluationCase("Is it safe to write user secrets to logs?", [LOGGING_RULE], SEMANTIC),
    EvaluationCase("Learn to code in Python", [PYTHON_INTRO], MIXED),
    EvaluationCase("What should I cook for dinner?", [CHICKEN], SEMANTIC),
    EvaluationCase("reset", [RESET_PASSWORD], KEYWORD),
    EvaluationCase("How do I fix a flat tyre?", [], UNANSWERABLE),
    EvaluationCase("What is the weather in London tomorrow?", [], UNANSWERABLE),
    EvaluationCase("How do I renew my passport?", [], UNANSWERABLE),
    EvaluationCase("Which shares should I invest in?", [], UNANSWERABLE),
    EvaluationCase("How often should I water an orchid?", [], UNANSWERABLE),
    # Harder: close to the corpus topics, but no document answers them
    EvaluationCase("How do I delete my account?", [], UNANSWERABLE),
    EvaluationCase("How do I deploy a Kubernetes cluster?", [], UNANSWERABLE),
]

# Catch a typo in a label, which would otherwise look like a search failure
assert all(document in documents for case in evaluation_cases for document in case.relevant)
