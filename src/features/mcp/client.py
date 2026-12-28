import asyncio
import os
from dotenv import load_dotenv
from mcp import Client, StdioServerParameters
from mcp.types import TextResourceContents, BlobResourceContents
from mcp.client.oauth import BearerAuth


load_dotenv()

auth = BearerAuth(os.environ["EREMOR_MCP_READER_TOKEN"])


def log_lines(message : str ):
    print("\n\n\n")
    print("\n\n\n")
    print(message) 
    print("\n\n\n")
    print("\n\n\n")

async def main():
    # server = StdioServerParameters(
    #     command="uv",
    #     args=["run", "python", "-m", "src.features.mcp.server"],
    # )

    server = "http://127.0.0.1:8000/mcp"

    async with Client(server, auth=auth) as client:
        tools = await client.list_tools()
        resources = await client.list_resources()
        prompts = await client.list_prompts()
        #log_lines("start")
       
        for prompt in prompts.prompts:
            print(prompt.name)
            print(prompt.description)
            print(prompt.arguments)


        #log_lines("architecture_review: get_prompt")

        result = await client.get_prompt(
            "architecture_review",
            arguments={
                "language": "TypeScript",
                "code": "const a: any = 10;"
            }
        )

        #log_lines("architecture_review: response")
        #print(result.messages)
        # for resource in resources.resources:
        #     print(resource.uri)
        
        # result = await client.read_resource(
        #     "eremor://rules/architecture"
        # )
        # contents :  list[TextResourceContents | BlobResourceContents]  =  result.contents
        # if contents and isinstance(contents[0], TextResourceContents):
        #     rules_text: str = contents[0].text
        #     print("\n\n\n")
        #     print(rules_text)

        #print("\n\n\n")
        await execute_tool(
            "search_knowledge_base",
            client,
            {"query": "React useEffect rules", "top_k": 3}
        )

        templates = await client.list_resource_templates()
        # print("----------------")
        # print("\n\n\n")
        # print("\n\n\n")
 
        for template in templates.resource_templates:
            print(template.name)
            print(template.uri_template)

        uri = templates.resource_templates[0].uri_template.replace("{category}", "testing")
        #print("\n\n\n")
        result = await client.read_resource(uri)
        contents :  list[TextResourceContents | BlobResourceContents]  =  result.contents
        if contents and isinstance(contents[0], TextResourceContents):
            rules_text: str = contents[0].text
            # print("\n\n\n")
            # print(rules_text)


async def execute_tool(
    tool_name: str,
    client: Client,
    arguments: dict
):
    result = await client.call_tool(tool_name, arguments)

    print(result.structured_content)        

if __name__ == "__main__":
    asyncio.run(main())