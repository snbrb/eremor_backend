from typing import TypedDict, Literal, cast, Annotated
from pydantic import BaseModel
from langgraph.graph import StateGraph, START, END
from ..langchain.utils.shared import model
import operator


class SupervisorState(TypedDict):
    task: str
    next_node: str
    results: Annotated[list[str], operator.add]
    attempts: int
    max_attempts: int


class RoutingDecision(BaseModel):
    next_node: Literal[
        "architect",
        "developer",
        "tester",
        "finish"
    ]
    reason: str


routing_model = model.with_structured_output(RoutingDecision)


def supervisor(state: SupervisorState) -> dict:

    # Avoid unnecessary LLM calls once the limit is reached
    if state["attempts"] >= state["max_attempts"]:
        return {"next_node": "finish"}

    decision = cast(RoutingDecision, routing_model.invoke(
        f"""
        You are a supervisor coordinating software engineers.

        Architect: Architecture and system design.
        Developer: Implementation and code changes.
        Tester: Testing and quality assurance.

        Task: {state["task"]}

        Completed work:
        {state["results"]}

        Select the next specialist needed to complete the task.
        Do not repeat completed work.
        Select "finish" when all required work is completed.
        """
    ))

    print(f"Supervisor: {decision.next_node}")
    print(f"Reason: {decision.reason}")

    return {
        "next_node": decision.next_node,
        "attempts": state["attempts"] + 1
    }


def architect(state: SupervisorState) -> dict:
    return {"results": ["Architecture designed"]}


def developer(state: SupervisorState) -> dict:
    return {"results": ["Code implemented"]}


def tester(state: SupervisorState) -> dict:
    return {"results": ["Tests completed"]}


def route(state: SupervisorState) -> str:
    return state["next_node"]


builder = StateGraph(SupervisorState)

builder.add_node("supervisor", supervisor)
builder.add_node("architect", architect)
builder.add_node("developer", developer)
builder.add_node("tester", tester)

builder.add_edge(START, "supervisor")

builder.add_conditional_edges(
    "supervisor",
    route,
    {
        "architect": "architect",
        "developer": "developer",
        "tester": "tester",
        "finish": END
    }
)

builder.add_edge("architect", "supervisor")
builder.add_edge("developer", "supervisor")
builder.add_edge("tester", "supervisor")

graph = builder.compile()


if __name__ == "__main__":
    result = graph.invoke({
        "task": "Design, implement and test an authentication system",
        "next_node": "",
        "attempts": 0,
        "results": [],
        "max_attempts": 5,
    }, config={"recursion_limit": 20})

    print("\nFinal state:")
    print(result)