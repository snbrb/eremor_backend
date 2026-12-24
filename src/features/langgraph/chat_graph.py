from langgraph.graph import StateGraph, MessagesState, START, END
from langchain_core.messages import HumanMessage
from ..langchain.utils.shared import model
from langgraph.checkpoint.memory import InMemorySaver
from langchain_core.runnables import RunnableConfig

def chatbot(state: MessagesState) -> dict:
    response = model.invoke(state["messages"])

    return {
        "messages": [response]
    }

builder = StateGraph(MessagesState)
builder.add_edge(START, 'chatbot')
builder.add_node('chatbot', chatbot)
builder.add_edge('chatbot', END )

checkpointer = InMemorySaver()

graph = builder.compile(
    checkpointer=checkpointer
)

config : RunnableConfig = {
    "configurable": {
        "thread_id": "conversation-1"
    }
}
result = graph.invoke({
    "messages": [
        HumanMessage(content="My name is Bilal")
    ]
}, config=config)



print(result["messages"][-1].text)


result = graph.invoke({
    "messages": [
        HumanMessage(content="What is my name?")
    ]
}, config=config)




print(result["messages"][-1].text)