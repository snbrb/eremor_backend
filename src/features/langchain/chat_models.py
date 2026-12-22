from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
load_dotenv()

messages = [
    SystemMessage(
        content="You are a senior software architect. "
                "Keep your answers concise."
    ),
    HumanMessage(
        content="What is dependency injection?"
    )
]


model = ChatOpenAI(model="gpt-6-luna")

response = model.invoke(messages)

print(response.content)