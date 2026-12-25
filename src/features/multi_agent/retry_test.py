# Each specialist fails once, then succeeds. Fake agents, so no LLM calls.
from . import supervisor as s

calls = {"architect": 0, "developer": 0, "tester": 0}


def fail_first(name):
    calls[name] += 1
    print(f"{name}: attempt {calls[name]}")
    if calls[name] == 1:
        raise ConnectionError(f"temporary {name} failure")


def fake_run_agent(agent, prompt):
    name = "architect" if agent is s.architect_agent else "developer"
    fail_first(name)
    return f"{name} output"


def fake_run_review(prompt):
    fail_first("tester")
    return s.ReviewResult(approved=True, problems=[], suggestions=[], blocking_issues=[])


class FakeRouter:
    choices = iter(["architect", "developer"])  # tester and finish are automatic

    def invoke(self, prompt):
        return s.RoutingDecision(next_node=next(self.choices), reason="test")


s.run_agent = fake_run_agent
s.run_review = fake_run_review
s.routing_model = FakeRouter()

result = s.graph.invoke({
    "task": "test", "requires_code": True, "design": "", "code": "",
    "review": None, "next_node": "", "attempts": 0, "max_attempts": 6,
    "code_version": 0, "reviewed_version": 0, "status": ""
})

assert calls == {"architect": 2, "developer": 2, "tester": 2}
assert result["status"] == "completed"
assert result["attempts"] == 3  # a retry is not a new specialist execution
assert result["code_version"] == 1
print("All specialist nodes retried successfully")
