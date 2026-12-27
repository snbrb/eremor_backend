import asyncio

from langchain.agents import create_agent
from langchain.mcp import MCPAdapter
from ..langchain.utils.shared import model
from langchain.agents import create_agent



config = {
    "mcpServers": {
        "eremor": {
            "command": "uv",
            "args": [
                "run",
                "python",
                "-m",
                "src.features.mcp.server"
            ]
        }
    }
}

async def main():
    async with MCPAdapter(config) as adapter:
        tools = await adapter.list_tools()
        print(tools)

        agent = create_agent(
            model = model,
            tools= tools   
        )

        result = await agent.ainvoke({
        "messages": [
            {
                "role": "user",
                "content": "Multiply 5 by 8, then add 10."
            }
        ]
        }, config={"recursion_limit": 20})

        print(result)


        
if __name__ == "__main__":
    asyncio.run(main())


# Complete the remaining implementation yourself.

# Inside main():
# 1. Create a LangChain agent using our existing model.
# 2. Pass the discovered tools to create_agent().
# 3. Execute the agent using await agent.ainvoke().
# 4. Print the final response.