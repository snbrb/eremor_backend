from typing import TypedDict, Literal, cast
from langgraph.graph import StateGraph, START, END
from ..langchain.utils.shared import model
from pydantic import BaseModel
from .agents import architect_agent, testing_agent, developer_agent,run_agent


# Modify your existing implementation:
# - Add code_version and reviewed_version, initially zero.
# - Increment code_version whenever the developer produces code.
# - Update reviewed_version whenever the tester reviews code.
# - Force routing to the tester when the code version exceeds the reviewed version.
# - Introduce a completion status to distinguish successful completion from reaching the execution limit.

class SupervisorState(TypedDict):
    task: str
    design: str
    code: str
    review: str
    next_node: str
    attempts: int
    max_attempts: int
    code_version: int 
    reviewed_version: int 
    status: str  # "completed" or "limit_reached"




class RoutingDecision(BaseModel):
    next_node: Literal[
        "architect",
        "developer",
        "tester",
        "finish"
    ]
    reason: str

routing_model = model.with_structured_output(RoutingDecision)


def choose_next(state: SupervisorState) -> RoutingDecision:
    # New code must be reviewed first, so there is nothing to ask the LLM
    if state["code_version"] > state["reviewed_version"]:
        return RoutingDecision(
            next_node="tester",
            reason=f"Code version {state['code_version']} has not been reviewed"
        )

    decision = cast(RoutingDecision, routing_model.invoke(
        f"""
        You are a supervisor coordinating software engineers.

        architect: designs the solution.
        developer: writes and revises the code.
        tester: reviews and tests the code.

        Task: {state["task"]}

        Design:
        {state["design"]}

        Code:
        {state["code"]}

        Review:
        {state["review"]}

        Specialist executions used: {state["attempts"]} of {state["max_attempts"]}

        Choose the next specialist.
        If the review reports problems, request a revision.
        Code changed after the last review must be reviewed again.
        Select "finish" when the latest code has passed review.
        """
    ))

    return decision


def supervisor(state: SupervisorState) -> dict:
    decision = choose_next(state)

    print(f"Supervisor: {decision.next_node}")
    print(f"Reason: {decision.reason}")

    if decision.next_node == "finish":
        return {"next_node": "finish", "status": "completed"}

    # More work is needed, but no executions are left
    if state["attempts"] >= state["max_attempts"]:
        print(f"Limit of {state['max_attempts']} specialist executions reached")
        return {"next_node": "finish", "status": "limit_reached"}

    return {
        "next_node": decision.next_node,
        "attempts": state["attempts"] + 1
    }


def architect_node(state: SupervisorState) -> dict:
    design = run_agent(
        architect_agent,
        f"""
        Task: {state["task"]}
        Previous design: {state["design"]}
        Review feedback: {state["review"]}
        """
    )

    return {"design": design}



def developer_node(state: SupervisorState) -> dict:
    code = run_agent(
        developer_agent,
        f"""
        Task: {state["task"]}
        Design: {state["design"]}
        Previous code: {state["code"]}
        Review feedback: {state["review"]}

        There is no repository to read. This is a new, standalone project.
        Reply with the complete code itself.
        """
    )

    return {"code": code, "code_version": state["code_version"] + 1 }



def test_node(state: SupervisorState) -> dict:
    review = run_agent(
        testing_agent,
        f"""
        Task: {state["task"]}
        Design: {state["design"]}
        Code to review: {state["code"]}
        Previous review: {state["review"]}
        """
    )

    return {"review": review, "reviewed_version": state["code_version"]}



def route(state: SupervisorState) -> str:
    return state["next_node"]


builder = StateGraph(SupervisorState)

builder.add_node("supervisor", supervisor)
builder.add_node("architect", architect_node)
builder.add_node("developer", developer_node)
builder.add_node("tester", test_node)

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

# Every specialist returns control to the supervisor
builder.add_edge("architect", "supervisor")
builder.add_edge("developer", "supervisor")
builder.add_edge("tester", "supervisor")

graph = builder.compile()


if __name__ == "__main__":
    result = graph.invoke({
        "task": "Implement a user registration API using FastAPI",
        "design": "",
        "code": "",
        "review": "",
        "next_node": "",
        "attempts": 0,
        "max_attempts": 6,
        "code_version": 0,
        "reviewed_version": 0,
        "status": ""
    }, config={"recursion_limit": 20})

    print(f"\nStatus: {result['status']}")
    print(f"Specialist executions: {result['attempts']}")
    print(f"\nFinal code:\n{result['code']}")
    print(f"\nFinal review:\n{result['review']}")
