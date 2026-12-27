from mcp.server import MCPServer


mcp = MCPServer("Eremor")


@mcp.tool()
def multiply(a: int, b: int) -> int:
    """Multiply two integer numbers."""
    return a * b


@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two integer numbers."""
    return a + b



@mcp.tool()
def divide(a: int, b: int) -> float:
    """divide two integer numbers."""
    return a / b


if __name__ == "__main__":
    mcp.run(transport="stdio")