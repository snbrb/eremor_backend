from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
from langchain_core.runnables import RunnableConfig


class ApprovalState(TypedDict):
    code: str
    approved: bool | None
    status: str


def request_approval(state: ApprovalState) -> dict:
    # Pauses the graph here. On resume, this node runs again from the top
    # and interrupt() returns the value passed to Command(resume=...).
    approved = interrupt({
        "question": "Do you approve this code?",
        "code": state["code"]
    })
    return {"approved": approved}


def apply_changes(state: ApprovalState) -> dict:
    return {"status": "applied"}


def reject_changes(state: ApprovalState) -> dict:
    return {"status": "rejected"}


def route(state: ApprovalState) -> str:
    if state["approved"]:
        return "apply_changes"
    return "reject_changes"


builder = StateGraph(ApprovalState)

builder.add_node("request_approval", request_approval)
builder.add_node("apply_changes", apply_changes)
builder.add_node("reject_changes", reject_changes)

builder.add_edge(START, "request_approval")
builder.add_conditional_edges(
    "request_approval", route, ["apply_changes", "reject_changes"]
)
builder.add_edge("apply_changes", END)
builder.add_edge("reject_changes", END)

# The checkpointer saves the paused state so the graph can be resumed
graph = builder.compile(checkpointer=InMemorySaver())


if __name__ == "__main__":
    # thread_id identifies which paused run to resume
    config : RunnableConfig = {"configurable": {"thread_id": "review-1"}}

    result = graph.invoke({
        "code": "const a: number = 10;",
        "approved": False,
        "status": "pending"
    }, config=config)

    print(result["__interrupt__"][0].value)

    answer = input("Approve? (y/n): ").strip().lower()

    result = graph.invoke(Command(resume=answer == "y"), config=config)
    print(result)
