from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from .models.violations import ReviewResult
from typing import cast 
load_dotenv()


model = ChatOpenAI(model="gpt-6-luna")

structured_model = model.with_structured_output(
    ReviewResult,
    method="json_schema"
)

review_template = ChatPromptTemplate.from_messages([
    ("system",
     "You are a specialist {language} engineer. "
     "Review the supplied code against these rules:\n{rules}"),

    ("human", "Review the following code:\n{code}")
])

chain = review_template | structured_model


def format_rules(rules: list[str]) -> str:
    return "\n".join(f"- {rule}" for rule in rules)


responses = cast( list[ReviewResult], chain.batch([
    {
        "language": "TypeScript",
        "code": "const a: any = 78.34",
        "rules": format_rules(["Never use any as a variable type"]),
    },
    {
        "language": "Dart",
        "code": "final String a = 'bilal'; var b = 3;",
        "rules": format_rules(["Declare every variable with an explicit type"]),
    },
]) ) 

for response in responses:
    print(response.passed
    )