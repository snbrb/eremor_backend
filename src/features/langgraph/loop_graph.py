from  typing import TypedDict

from langgraph.graph import StateGraph, START, END

class GraphState(TypedDict):
    counter:int 
    target: int 
    attempts: int 
    max_attempt: int 


def increment(state: GraphState) -> dict:
    return {
        "counter": state["counter"] + 1,
        "attempts": state["attempts"] + 1
    }

def route(state: GraphState) -> str:
    if state['attempts'] >= state['max_attempt']:
        return END
    if state["counter"] >= state["target"]:
        return END

    return "increment"

builder  = StateGraph(GraphState)

builder.add_node("increment", increment)
builder.add_edge(START, "increment")
builder.add_conditional_edges("increment", route)
graph = builder.compile()

result = graph.invoke({
    "counter": 1,
    "target": 40,
    "attempts": 0,
    "max_attempt": 5
    }, config= {"recursion_limit": 20}
)

print(result)