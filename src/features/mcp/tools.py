from mcp.server import MCPServer

#create mcp object 
mcp = MCPServer("Eremor")


@mcp.tool()
def ss():
    ...

