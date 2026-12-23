import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph


class GraphState(TypedDict):
    messages: Annotated[list[str], operator.add]
    counter: int


def architect(state: GraphState) -> dict:
    return {"messages": ["Architecture designed"], "counter": 1}


def developer(state: GraphState) -> dict:
    return {"messages": ["Code implemented"], "counter": 2}


def reviewer(state: GraphState) -> dict:
    return {"messages": ["Code reviewed"], "counter": 3}


builder = StateGraph(GraphState)
builder.add_node("architect", architect)
builder.add_node("developer", developer)
builder.add_node("reviewer", reviewer)

builder.add_edge(START, "architect")
builder.add_edge("architect", "developer")
builder.add_edge("developer", "reviewer")
builder.add_edge("reviewer", END)

graph = builder.compile()


if __name__ == "__main__":
    result = graph.invoke({"messages": [], "counter": 0})
    print(result)
