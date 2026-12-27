import asyncio
from fastmcp import Client

async def main():
    client = Client("http://127.0.0.1:8001/mcp")

    try:
        await client.__aenter__()
        tools = await client.list_tools()

        print("MCP CONNECTED SUCCESSFULLY")
        print("Available tools:")

        for tool in tools:
            print(tool.name)

        print("Total tools:", len(tools))

    finally:
        await client.__aexit__(None, None, None)

asyncio.run(main())