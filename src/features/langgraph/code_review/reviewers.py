from langchain_core.prompts import ChatPromptTemplate
from typing import cast

from ...langchain.utils.shared import model
from .models import ReviewResult, ReviewState
from .knowledge import get_rules


def architecture_review(state: ReviewState) -> dict:
    rules = get_rules("architecture.md")

    result = cast(ReviewResult, review_chain.invoke({
        "category": "architecture",
        "rules": rules,
        "code": state["code"]
    }))

    return {"findings": result.findings}


def security_review(state: ReviewState) -> dict:
    rules = get_rules("security.md")
    
    result = cast(ReviewResult, review_chain.invoke({
        "category": "security",
        "rules": rules,
        "code": state["code"]
    }))

    return {"findings": result.findings}

def testing_review(state: ReviewState) -> dict:
    rules = get_rules("testing.md")
    
    result = cast(ReviewResult, review_chain.invoke({
        "category": "testing",
        "rules": rules,
        "code": state["code"]
    }))

    return {"findings": result.findings}

def aggregate(state: ReviewState) -> dict:
   return {
        "report": "\n".join(str(f) for f in state["findings"])
    }


template = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a specialist {category} code reviewer. "
        "Review the supplied code against the provided rules. "
        "Report only violations supported by those rules. "
        "Do not invent violations."
    ),
    (
        "human",
        "Rules:\n{rules}\n\nCode:\n{code}"
    )
])

structured_model = model.with_structured_output(ReviewResult)

review_chain = template | structured_model


if __name__ == "__main__":
    code = """
    function Profile({ firstName, lastName }) {
        const [fullName, setFullName] = useState("");

        useEffect(() => {
            setFullName(firstName + " " + lastName);
        }, [firstName, lastName]);

        return <div>{fullName}</div>;
    }
    """

    state: ReviewState = {
        "code": code,
        "findings": [],
        "report": ""
    }

    result = architecture_review(state)

    print(result)