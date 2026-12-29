import json

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.syntax import Syntax

from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    ToolMessage
)

console = Console()


def display_messages(messages):

    
    for message in messages:

        if isinstance(message, HumanMessage):
            console.print(
                Panel(Markdown(message.text),
                      title="User",
                      border_style="blue")
            )

        elif isinstance(message, AIMessage):

            for call in message.tool_calls:
                console.print(
                    Panel(
                        Syntax(
                            json.dumps(call["args"], indent=2),
                            "json",
                            theme="monokai"
                        ),
                        title=f"Calling tool: {call['name']}",
                        border_style="yellow"
                    )
                )

            if message.text:
                console.print(
                    Panel(Markdown(message.text),
                          title="AI Response",
                          border_style="green")
                )

        elif isinstance(message, ToolMessage):
            console.print(
                Panel(
                    Markdown(message.text),
                    title=f"Tool Result: {message.name}",
                    border_style="cyan"
                )
            )


def main(divide_by: int ):
    try:
        result = 10 / divide_by
    except ZeroDivisionError:
        print("Can't divide by zero")
        return 0
    else:
        print("else section")
    finally:
        print("always print finally in exp and not in exp and in else")

if __name__ == "__main__":
    main(0)