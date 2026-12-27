import asyncio

from mcp import Client, StdioServerParameters


async def main():
    server = StdioServerParameters(
        command="uv",
        args=["run", "python", "-m", "src.features.mcp.server"],
    )

    async with Client(server) as client:
        tools = await client.list_tools()

        for tool in tools.tools:
            print(f"Tool: {tool.name}")

            print(tool.input_schema)
            await execute_tool(tool.name, client=client)


async def execute_tool(tool_name: str, client: Client):
    
    result = await client.call_tool(
    tool_name,
    {"a": 5, "b": 8},
)

    print(result.structured_content)        

if __name__ == "__main__":
    asyncio.run(main())