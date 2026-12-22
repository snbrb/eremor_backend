from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from .models.voilations import ReviewResult

load_dotenv()

template = ChatPromptTemplate.from_messages([
    ("system", "You are a senior {language} developer."),
    ("human", "Explain {topic} in simple words.")
])

prompt = template.invoke({
    "language": "Python",
    "topic": "Dependency injection"
})

print(prompt)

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

chain = review_template | model | StrOutputParser()

# review_prompt = review_template.invoke(input={
#     "language": "Typescript",
#     "code": "const a:any = 78.34",
#     "rules": [
#         "Never use any for variable type"
#     ]
# })

response = chain.invoke(input={
    "language": "Typescript",
    "code": "const a:any = 78.34",
    "rules": [
        "Never use any for variable type"
    ]
})

print(response)
print('\n\n\n\n')

response = chain.invoke(input={
    "language": "dart",
    "code": "final String a = 'bilal';  var b = 3;",
    "rules": [
        "declare every variable with type "
    ]
})

print(response)