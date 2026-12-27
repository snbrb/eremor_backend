from mcp.server import MCPServer


mcp = MCPServer("Calculator")


@mcp.tool()
def multiply(a: int, b: int) -> int:
    """Multiply two integer numbers."""
    return a * b


@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two integer numbers."""
    return a + b


@mcp.tool()
def subtract(a: int, b: int) -> int:
    """Subtract two integer numbers."""
    return a - b


@mcp.tool()
def divide(a: int, b: int) -> float:
    """Divide two integer numbers."""
    return a / b


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8001
    )
