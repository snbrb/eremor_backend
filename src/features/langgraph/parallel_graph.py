import operator
from typing import TypedDict, Annotated
from langgraph.graph import END, START, StateGraph
import time

class ReviewState(TypedDict):
    code: str
    findings: Annotated[list[str], operator.add]
    report: str



def architecture_review(state: ReviewState) -> dict:
    time.sleep(2)

    return {
        "findings": ["API service is missing"]
    }


def security_review(state: ReviewState) -> dict:
    time.sleep(2)

    return {
        "findings": ["Sensitive data is being logged"]
    }

def testing_review(state:ReviewState) -> dict:
    time.sleep(2)
    return {
        "findings": ["test results are published now. all test run"]
    }
def aggregate(state: ReviewState) -> dict:
    return {
        "report": "some report"
    }

builder = StateGraph(ReviewState)

builder.add_node("architecture", architecture_review)
builder.add_node("security", security_review)
builder.add_node("test", testing_review)

builder.add_node("aggregate", aggregate)

builder.add_edge(START, "architecture")
builder.add_edge(START, "security")
builder.add_edge(START, "test")



builder.add_edge(
    ["architecture", "security", "test"],
    "aggregate"
)

builder.add_edge("aggregate", END)

graph = builder.compile()
start_time = time.perf_counter()
result = graph.invoke({
    "code": "",
    "findings": [],
    "report": ""
})

print( time.perf_counter() - start_time )
print(result)