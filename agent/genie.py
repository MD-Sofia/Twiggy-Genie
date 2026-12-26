import asyncio
import sys
import json
import re
import requests

from ollama import chat
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from agent.prompts import SYSTEM_PROMPT

MODEL = "llama3.2:3b"
API = "http://127.0.0.1:8000"


def parse_response(output):
    try:
        return json.loads(output)
    except (json.JSONDecodeError, TypeError):
        return {}


def display_food_results(output):
    data = parse_response(output)

    if isinstance(data, dict):
        items = data.get("results", [])
    elif isinstance(data, list):
        items = data
    else:
        items = []

    if not items:
        print("\nGenie: No matching foods found.")
        return []

    items.sort(
        key=lambda x: float(x.get("rating") or 0),
        reverse=True
    )

    items = items[:5]

    print("\nGenie: Top matching foods:\n")

    for i, item in enumerate(items, 1):
        print(f"{i}. {item['name']}")
        print(f"   Price: Rs.{item['price']}")
        print(f"   Rating: {item.get('rating', 'N/A')}")
        print(f"   Dish ID: {item.get('id', 'N/A')}")
        print(f"   Restaurant: {item.get('restaurant_id', 'N/A')}")
        print(f"   Preparation: {item.get('prep_minutes', 'N/A')} min")
        print()

    print("Genie: Which food would you like to order?")
    return items


def display_cart(data):
    items = data.get("items", [])

    if not items:
        print("\nGenie: Your cart is empty.")
        return

    print("\nGenie: Your cart:\n")

    for item in items:
        print(
            f"- {item['name']} | "
            f"Quantity: {item['quantity']} | "
            f"Rs.{item['price']}"
        )

    print(f"\nTotal: Rs.{data.get('total', 0)}")


async def call_tool(session, name, arguments):
    print(f"\n[Tool] {name}")

    result = await session.call_tool(
        name,
        arguments=arguments
    )

    output = "\n".join(
        item.text for item in result.content
        if item.type == "text"
    )

    data = parse_response(output)

    if result.isError or (
        isinstance(data, dict) and "error" in data
    ):
        print("\nGenie: Operation failed.")
        print(output)
        return None

    return data


async def run_genie():
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "mcp_server.server"]
    )

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.list_tools()

            tools = [
                {
                    "type": "function",
                    "function": {
                        "name": t.name,
                        "description": t.description or "",
                        "parameters": t.inputSchema
                    }
                }
                for t in result.tools
            ]

            valid_tools = {
                t["function"]["name"] for t in tools
            }

            last_results = []

            messages = [{
                "role": "system",
                "content": SYSTEM_PROMPT + """
Use tools for food searches.
Never invent food details or IDs.
Do not claim an operation succeeded without tool confirmation.
"""
            }]

            print("\n================================")
            print("     TWIGGY GENIE AI")
            print("================================")
            print("Your AI Food Ordering Assistant")
            print("Type 'exit' to stop.\n")

            while True:
                user_input = input("You: ").strip()

                if user_input.lower() == "exit":
                    print("Genie: Goodbye!")
                    break

                if not user_input:
                    continue

                text = user_input.lower()

                try:
                    # VIEW CART
                    if "cart" in text and any(
                        word in text for word in
                        ["show", "view", "my cart"]
                    ) and not any(
                        word in text for word in
                        ["add", "remove", "clear"]
                    ):
                        data = await call_tool(
                            session, "view_cart", {}
                        )
                        if isinstance(data, dict):
                            display_cart(data)
                        continue

                    # ADD FOOD USING REAL DISH ID
                    if "add" in text and "cart" in text:
                        match = re.search(
                            r"\bD\d{4}\b",
                            user_input,
                            re.IGNORECASE
                        )

                        dish_id = (
                            match.group().upper()
                            if match else None
                        )

                        if not dish_id:
                            matches = [
                                item for item in last_results
                                if item["name"].lower() in text
                            ]

                            if len(matches) == 1:
                                dish_id = matches[0]["id"]

                        if not dish_id:
                            print(
                                "Genie: Please select a dish ID "
                                "from the search results."
                            )
                            continue

                        data = await call_tool(
                            session,
                            "add_food_to_cart",
                            {
                                "dish_id": dish_id,
                                "quantity": 1
                            }
                        )

                        if isinstance(data, dict) and "items" in data:
                            print("\nGenie: Food added successfully!")
                            display_cart(data)

                        continue

                    # CONFIRM ORDER
                    if any(
                        phrase in text for phrase in
                        ["place my order", "confirm order",
                         "place order", "checkout"]
                    ):
                        approval = input(
                            "Place order? Type YES to confirm: "
                        )

                        if approval.strip() != "YES":
                            print("Genie: Order cancelled.")
                            continue

                        data = await call_tool(
                            session, "confirm_order", {}
                        )

                        if isinstance(data, dict) and (
                            data.get("status") == "confirmed"
                        ):
                            print("\nGenie: Order confirmed!")
                            print("Order ID:", data.get("order_id"))
                            print("Total: Rs.", data.get("total"))
                        continue

                    # AI SEARCH AND OTHER REQUESTS
                    messages.append({
                        "role": "user",
                        "content": user_input
                    })

                    for _ in range(6):
                        response = chat(
                            model=MODEL,
                            messages=messages,
                            tools=tools
                        )

                        message = response.message
                        messages.append(message)

                        if not message.tool_calls:
                            print("\nGenie:", message.content)
                            break

                        searched = False

                        for call in message.tool_calls:
                            name = call.function.name
                            args = call.function.arguments

                            if isinstance(args, str):
                                args = json.loads(args)

                            if name not in valid_tools:
                                continue

                            # Only direct user commands can order.
                            if name in (
                                "confirm_order",
                                "add_food_to_cart"
                            ):
                                print(
                                    "\nGenie: Please use an explicit "
                                    "cart or order command."
                                )
                                continue

                            data = await call_tool(
                                session, name, args
                            )

                            if data is None:
                                break

                            output = json.dumps(data)

                            messages.append({
                                "role": "tool",
                                "tool_name": name,
                                "content": output
                            })

                            if name == "search_food":
                                last_results = display_food_results(
                                    output
                                )
                                searched = True

                        if searched:
                            break

                except Exception as e:
                    print("\nGenie error:", e)
                    messages = [messages[0]]


if __name__ == "__main__":
    asyncio.run(run_genie())