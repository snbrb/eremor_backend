from .reviewers import ReviewResult, ReviewState, testing_review, architecture_review, security_review, aggregate
import time
from langgraph.graph import StateGraph, START, END
from .code import code
builder = StateGraph(ReviewState)

builder.add_node("testing", testing_review)
builder.add_node("architecture", architecture_review)
builder.add_node("security", security_review)
builder.add_node("aggregate", aggregate)


builder.add_edge(START, "testing")
builder.add_edge(START, "architecture")
builder.add_edge(START, "security")


builder.add_edge(
    ["architecture", "security", "testing"],
    "aggregate"
)

builder.add_edge("aggregate", END )

graph = builder.compile()

start = time.perf_counter()

result = graph.invoke({
    "code": code,
    "findings": [],
    "report": "",
})

print(result["report"])
print(f"Execution time: {time.perf_counter() - start:.2f}s")

print(result)