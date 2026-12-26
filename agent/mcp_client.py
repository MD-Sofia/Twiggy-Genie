import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import json


async def test_mcp():

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "mcp_server.server"]
    )

    async with stdio_client(server_params) as (
        read, write
    ):

        async with ClientSession(
            read, write
        ) as session:

            await session.initialize()

            print("\nMCP Connected Successfully!")

            result = await session.list_tools()

            for tool in result.tools:

                print("\n" + "=" * 50)

                print("Tool Name:", tool.name)

                print("Description:", tool.description)

                print("Parameters:")

                print(
                    json.dumps(
                        tool.inputSchema,
                        indent=4
                    )
                )


if __name__ == "__main__":
    asyncio.run(test_mcp())