import asyncio
from mcp_server.server import mcp


async def main():
    print("Adding food to cart...")
    result = await mcp.call_tool(
        "add_food_to_cart",
        {"dish_id": "D0053", "quantity": 1}
    )
    print(result)

    print("\nViewing cart...")
    result = await mcp.call_tool("view_cart", {})
    print(result)


if __name__ == "__main__":
    asyncio.run(main())