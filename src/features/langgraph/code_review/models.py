import operator
from typing import TypedDict, Annotated
from pydantic import BaseModel


class Finding(BaseModel):
    category: str
    rule: str
    description: str
    suggestion: str


class ReviewResult(BaseModel):
    findings: list[Finding]


class ReviewState(TypedDict):
    code: str
    findings: Annotated[list[Finding], operator.add]
    report: str