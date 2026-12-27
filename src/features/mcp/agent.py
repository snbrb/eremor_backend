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
    

        agent = create_agent(
            model = model,
            tools= tools   
        )

        result = await agent.ainvoke({
        "messages": [
            {
                "role": "user",
                "content": (
                    "Can I use React useEffect to calculate derived state? "
                    "Answer using Eremor's engineering documentation "
                    "and cite your sources."
                )
            }
        ]
        }, config={"recursion_limit": 20})

        print(result)


        
if __name__ == "__main__":
    asyncio.run(main())

