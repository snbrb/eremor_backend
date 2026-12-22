from langchain_core.messages import ToolMessage,SystemMessage,HumanMessage, AIMessage,BaseMessage
from .utils.shared import model, messages
from .tools.math_tools import multiply, math_tools



model_with_tools = model.bind_tools(
    list(math_tools.values())
)

messages : list[BaseMessage] = [
    HumanMessage(
        content="Multiply 5 by 8, then add 10 to the result. "
                "Use the tools for both operations."
    )
]

MAX_ITERATIONS = 10

for iteration in range(MAX_ITERATIONS):

    response = model_with_tools.invoke(messages)
    messages.append(response)

    # If no tools are requested, return the answer
    if not response.tool_calls:
        print(response.text)
        break

    # Execute the requested tools
    for tool_call in response.tool_calls:
        print(
            f"Executing: {tool_call['name']} "
            f"with {tool_call['args']}"
         )
        selected_tool = math_tools[tool_call["name"]]

        result = selected_tool.invoke(tool_call["args"])

        messages.append(
            ToolMessage(
                content=str(result),
                tool_call_id=tool_call["id"]
            )
        )

else:
    print("Maximum iterations reached.")