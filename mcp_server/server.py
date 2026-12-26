from mcp.server.fastmcp import FastMCP
import requests

mcp = FastMCP("Twiggy Genie")

BASE_URL = "http://127.0.0.1:8000"


def call_api(method: str, path: str, **kwargs):
    try:
        response = requests.request(
            method,
            BASE_URL + path,
            timeout=30,
            **kwargs
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as e:
        return {"error": str(e)}


@mcp.tool()
def search_food(
    name: str = "",
    veg_type: str = "",
    max_price: float = 500
) -> dict:
    """
    Search food by dish name, dietary type and price.
    For general vegetarian searches, leave name empty.
    """

    name = name.strip().lower()
    veg_type = veg_type.strip().lower()

    # Normalize dietary categories
    if veg_type in ["veg", "vegetarian"]:
        veg_type = "vegetarian"

    elif veg_type in ["non veg", "non-veg", "non vegetarian"]:
        veg_type = "non-vegetarian"

    # Remove generic food names
    generic_names = {
        "food",
        "foods",
        "vegetarian food",
        "veg food",
        "vegetarian",
        "veg",
        "all food",
        "all foods",
        "dishes",
        "food options"
    }

    if name in generic_names:
        name = ""

    params = {
        "max_price": max_price
    }

    if name:
        params["name"] = name

    if veg_type:
        params["veg_type"] = veg_type

    return call_api(
        "GET",
        "/search",
        params=params
    )


@mcp.tool()
def recommend_food(
    diet: str = "veg",
    max_price: float = 300,
    min_spice: int = 1,
    exclude_allergen: str = "",
    jain_only: bool = False
) -> dict:
    """Recommend food using dietary preferences."""

    return call_api(
        "GET",
        "/recommend",
        params={
            "diet": diet,
            "max_price": max_price,
            "min_spice": min_spice,
            "exclude_allergen": exclude_allergen,
            "jain_only": jain_only
        }
    )


@mcp.tool()
def add_food_to_cart(
    dish_id: str,
    quantity: int = 1
) -> dict:
    """Add a selected dish to the cart."""

    return call_api(
        "POST",
        "/cart/add",
        json={
            "dish_id": dish_id,
            "quantity": quantity
        }
    )


@mcp.tool()
def view_cart() -> dict:
    """View cart items and total price."""

    return call_api("GET", "/cart")


@mcp.tool()
def remove_food(dish_id: str) -> dict:
    """Remove a dish from the cart."""

    return call_api(
        "DELETE",
        f"/cart/remove/{dish_id}"
    )


@mcp.tool()
def confirm_order() -> dict:
    """Confirm the order after user approval."""

    return call_api(
        "POST",
        "/order/confirm"
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")