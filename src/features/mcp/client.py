import asyncio

from mcp import Client, StdioServerParameters


async def main():
    server = StdioServerParameters(
        command="uv",
        args=["run", "python", "-m", "src.features.mcp.server"],
    )

    async with Client(server) as client:
        tools = await client.list_tools()
        await execute_tool(
            "search_knowledge_base",
            client,
            {"query": "React useEffect rules", "top_k": 3}
        )

        


async def execute_tool(
    tool_name: str,
    client: Client,
    arguments: dict
):
    result = await client.call_tool(tool_name, arguments)
    print(result.structured_content)        

if __name__ == "__main__":
    asyncio.run(main())