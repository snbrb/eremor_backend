import asyncio
from langchain.mcp import MCPAdapter
from ..langchain.utils.shared import model
from langchain.agents import create_agent
from ...utils import display_messages
import os

from dotenv import load_dotenv

load_dotenv()

config = {
    "mcpServers": {
        "eremor": {
            "url": "http://127.0.0.1:8000/mcp",
            "headers": {
                "Authorization": f"Bearer {os.environ['EREMOR_MCP_READER_TOKEN']}"
            },
        },
        "calculator": {
            "url": "http://127.0.0.1:8001/mcp"
        },
    }
}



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


async def main():
    async with MCPAdapter(config) as adapter:
        tools = await adapter.list_tools()
    

        agent = create_agent(
            model = model,
            tools= tools ,
            system_prompt=""" using security_test_document"""
        )

        result = await agent.ainvoke({
        "messages": [
            {
                "role": "user",
                "content": (
                    "Retrieve the sample React architecture document and summarise its engineering rules using security tool"
                )
            }
        ]
        }, config={"recursion_limit": 20})

        display_messages(result["messages"])


        
if __name__ == "__main__":
    asyncio.run(main())

