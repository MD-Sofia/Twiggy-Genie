from backend.database import dishes
from uuid import uuid4

cart = {}
orders = []


def add_to_cart(dish_id: str, quantity: int):
    if quantity < 1:
        raise ValueError("Quantity must be at least 1")

    dish = next(
        (d for d in dishes if d["id"] == dish_id),
        None
    )

    if dish is None:
        raise ValueError("Dish not found")

    if dish_id in cart:
        cart[dish_id]["quantity"] += quantity
    else:
        cart[dish_id] = {
            "dish_id": dish_id,
            "name": dish["name"],
            "restaurant_id": dish["restaurant_id"],
            "price": dish["price"],
            "quantity": quantity
        }

    return get_cart()


def get_cart():
    items = list(cart.values())

    total = sum(
        item["price"] * item["quantity"]
        for item in items
    )

    return {
        "items": items,
        "total": round(total, 2)
    }


def remove_from_cart(dish_id: str):
    if dish_id not in cart:
        raise ValueError("Item not in cart")

    del cart[dish_id]
    return get_cart()


def clear_cart():
    cart.clear()
    return get_cart()


def place_order():
    if not cart:
        raise ValueError("Cart is empty")

    restaurant_ids = {
        item["restaurant_id"]
        for item in cart.values()
    }

    if len(restaurant_ids) > 1:
        raise ValueError("Order from one restaurant at a time")

    cart_data = get_cart()

    order = {
        "order_id": str(uuid4()),
        "restaurant_id": next(iter(restaurant_ids)),
        "items": [item.copy() for item in cart_data["items"]],
        "total": cart_data["total"],
        "status": "confirmed"
    }

    orders.append(order)
    cart.clear()

    return order