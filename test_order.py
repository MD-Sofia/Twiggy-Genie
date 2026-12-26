import asyncio
from mcp_server.server import mcp

async def main():
    print("Viewing cart...")
    cart = await mcp.call_tool("view_cart", {})
    print(cart)

    print("\nConfirming order...")
    result = await mcp.call_tool("confirm_order", {})
    print(result)

if __name__ == "__main__":
    asyncio.run(main())