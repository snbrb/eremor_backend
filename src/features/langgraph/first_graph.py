from pydantic import BaseModel
from ..rag.chroma_store import create_store

from langchain_core.prompts import ChatPromptTemplate
from ..langchain.utils.shared import model

class Finding(BaseModel):
    rule: str
    description: str
    suggestion: str


class ReviewResult(BaseModel):
    findings: list[Finding]



vector_store = create_store()


def get_rules2(source: str) -> str:
    result = vector_store.get(
        where={"source": source},
        include=["documents"]
    )

    documents = result["documents"]

    if not documents:
        raise ValueError(f"No rules found for {source}")

    return "\n\n".join(documents)



template = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a specialist {speciality} code reviewer. "
        "Review the code against the supplied rules. "
        "Only report violations supported by the supplied rules. "
        "Do not invent violations."
    ),
    (
        "human",
        "Rules:\n{rules}\n\nCode:\n{code}"
    )
])

structured_model = model.with_structured_output(
    ReviewResult
)

review_chain = template | structured_model