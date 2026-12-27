import asyncio
from langchain.mcp import MCPAdapter
from ..langchain.utils.shared import model
from langchain.agents import create_agent



# config = {
#     "mcpServers": {
#         "eremor": {
#             "command": "uv",
#             "args": [
#                 "run",
#                 "python",
#                 "-m",
#                 "src.features.mcp.server"
#             ]
#         }
#     }
# }

config = {
    "mcpServers": {
        "eremor": {
            "url": "http://127.0.0.1:8000/mcp"
        },
        "calculator": {
            "url": "http://127.0.0.1:8001/mcp"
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
                    "Explain Eremor's rules regarding React useEffect, "
                    "and calculate 25 multiplied by 8."
                )
            }
        ]
        }, config={"recursion_limit": 20})

        print(result)


        
if __name__ == "__main__":
    asyncio.run(main())

