from typing import TypedDict, Literal
from langgraph.graph import StateGraph, START, END

class GraphState(TypedDict):
    number: int
    result: int
    is_even: bool



def multiply(state: GraphState) -> dict:
    return {
        "result": state["number"] * 2
    }

def add(state: GraphState) -> dict:
    return {
        "result": state["result"] + 10
    }

def subtract(state: GraphState) -> dict:
    return {
        "result": state["result"] - 3
    }

def check_number(state: GraphState) -> dict:
    return {
        "is_even": state["number"] % 2 == 0
    }

def route(state: GraphState) -> Literal["multiply", "add"]:
    if state["is_even"]:
        return "multiply"

    return "add"

builder = StateGraph(GraphState)

# Register nodes
builder.add_node("multiply", multiply)
builder.add_node("add", add)
builder.add_node("subtract", subtract)
builder.add_node("check_number", check_number)

# Define execution order

builder.add_edge(START, "check_number")

builder.add_conditional_edges(
    "check_number",
    route
)


builder.add_edge("multiply", END)
builder.add_edge("add", END)

# Compile the graph
graph = builder.compile()

# Execute
result = graph.invoke({
    "number": 6,
    "result": 0,
    "is_even": False 
})

print(result)