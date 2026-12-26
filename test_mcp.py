import asyncio
from mcp_server.server import mcp


async def main():

    print("Available MCP Tools:")

    tools = await mcp.list_tools()

    for tool in tools:
        print("-", tool.name)

    print("\nTesting Food Search...")

    result = await mcp.call_tool(
        "search_food",
        {
            "name": "Paneer",
            "max_price": 500
        }
    )

    print(result)


if __name__ == "__main__":
    asyncio.run(main())