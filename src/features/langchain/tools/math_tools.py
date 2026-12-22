from langchain_core.tools import tool


@tool
def multiply(a: int, b: int) -> int:
    """Multiply two integer numbers."""
    print("Multiply function executed")
    return a * b


@tool
def add(a: int, b: int) -> int:
    """Add two integer numbers."""
    return a + b

@tool
def subtract(a: int, b: int) -> int:
    """Subtract two integer numbers."""
    return a - b


@tool
def divide(a: int, b: int) -> float:
    """Divide two integer numbers."""
    return a / b

math_tools = {
    "multiply": multiply,
    "add": add,
    "subtract": subtract,
    "divide": divide
}
