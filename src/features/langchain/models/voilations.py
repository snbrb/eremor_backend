from pydantic import BaseModel, Field
from typing import Literal

class Violation(BaseModel):
    rule: str
    severity: Literal["error", "warning", "info"]
    description: str
    suggestion: str


class ReviewResult(BaseModel):
    passed: bool
    violations: list[Violation]
