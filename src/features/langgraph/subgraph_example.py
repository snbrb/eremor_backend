from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    number: int



class AnotherChildState(TypedDict):
    number: int




class ChildState(TypedDict):
    number: int

# Child graph: multiply by 2, then add 10
def multiply(state: ChildState):
    return {"number": state["number"] * 2}


def add(state: ChildState):
    return {"number": state["number"] + 10}


def divide(state: AnotherChildState):
     return {"number": state["number"] / 2}



another_child_builder = StateGraph(AnotherChildState)
another_child_builder.add_node("divide", divide)
another_child_builder.add_edge(START, "divide")
another_child_builder.add_edge("divide", END)
another_child_graph = another_child_builder.compile()


child_builder = StateGraph(ChildState)
child_builder.add_node("multiply", multiply)
child_builder.add_node("add", add)
child_builder.add_node("another_child", another_child_graph)

child_builder.add_edge(START, "multiply")
child_builder.add_edge("multiply", "add")
child_builder.add_edge("add", "another_child" )

child_graph = child_builder.compile()




# Parent graph: uses the compiled child graph as a node
parent_builder = StateGraph(State)
parent_builder.add_node("child", child_graph)
parent_builder.add_edge(START, "child")
parent_builder.add_edge("child", END)
parent_graph = parent_builder.compile()


if __name__ == "__main__":
    print(parent_graph.invoke({"number": 5}))
