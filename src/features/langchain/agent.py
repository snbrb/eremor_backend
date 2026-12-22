from .tools.math_tools import math_tools
from .utils.shared import model, messages
from langchain.agents import create_agent


agent = create_agent(
    model=model,
    tools=list(math_tools.values()),
    system_prompt=(
        "You are a mathematical assistant. "
        "Always use the available tools for calculations."
    )
)

result = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": "Multiply 5 by 8, then add 10."
        }
    ]
}, config={"recursion_limit": 20})

print(result["messages"][-1].text)