from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from backend.database import dishes, restaurants, intents
from backend.guardrails import is_eligible
from backend.commerce import (
    add_to_cart,
    get_cart,
    remove_from_cart,
    clear_cart,
    place_order
)

app = FastAPI(
    title="Twiggy Genie API",
    description="AI-powered food ordering backend",
    version="1.0.0"
)


# Home API
@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie API",
        "status": "Running"
    }


# Health Check API
@app.get("/health")
def health():
    return {
        "status": "healthy",
        "total_dishes": len(dishes),
        "total_restaurants": len(restaurants),
        "total_intents": len(intents)
    }


# Get All Dishes
@app.get("/dishes")
def get_dishes():
    return dishes


# Get All Restaurants
@app.get("/restaurants")
def get_restaurants():
    return restaurants


# Get Dish by ID
@app.get("/dishes/{dish_id}")
def get_dish(dish_id: str):
    for dish in dishes:
        if dish["id"] == dish_id:
            return dish

    raise HTTPException(
        status_code=404,
        detail="Dish not found"
    )


# Get Restaurant by ID
@app.get("/restaurants/{restaurant_id}")
def get_restaurant(restaurant_id: str):
    for restaurant in restaurants:
        if restaurant["id"] == restaurant_id:
            return restaurant

    raise HTTPException(
        status_code=404,
        detail="Restaurant not found"
    )


# Search Dishes
@app.get("/search")
def search_dishes(
    name: str = "",
    veg_type: str = "",
    max_price: float | None = None
):
    aliases = {
        "vegetarian": "veg",
        "non-vegetarian": "nonveg",
        "non vegetarian": "nonveg",
        "non-veg": "nonveg"
    }

    name = name.strip().lower()
    veg_type = veg_type.strip().lower()
    veg_type = aliases.get(veg_type, veg_type)

    results = []

    for dish in dishes:

        if name not in dish["name"].lower():
            continue

        if veg_type and dish["veg_type"].lower() != veg_type:
            continue

        if max_price is not None and dish["price"] > max_price:
            continue

        results.append(dish)

    return {
        "count": len(results),
        "results": results
    }


# AI Food Recommendation API
@app.get("/recommend")
def recommend_food(
    diet: str = "veg",
    max_price: float = 300,
    min_spice: int = Query(1, ge=1, le=5),
    exclude_allergen: str = "",
    jain_only: bool = False
):
    excluded = [
        item.strip().lower()
        for item in exclude_allergen.split(",")
        if item.strip()
    ]

    results = []

    for dish in dishes:
        if is_eligible(
            dish,
            diet=diet,
            excluded_allergens=excluded,
            max_price=max_price,
            min_spice=min_spice,
            jain_only=jain_only
        ):
            results.append(dish)

    results.sort(
        key=lambda dish: float(
            dish.get("rating", 0) or 0
        ),
        reverse=True
    )

    return {
        "count": len(results),
        "results": results[:10]
    }


# Cart Request Model
class CartRequest(BaseModel):
    dish_id: str
    quantity: int = Field(default=1, ge=1)


# Add Food to Cart
@app.post("/cart/add")
def api_add_to_cart(request: CartRequest):
    try:
        return add_to_cart(
            request.dish_id,
            request.quantity
        )
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


# View Cart
@app.get("/cart")
def api_get_cart():
    return get_cart()


# Remove Item from Cart
@app.delete("/cart/remove/{dish_id}")
def api_remove_item(dish_id: str):
    try:
        return remove_from_cart(dish_id)
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


# Clear Cart
@app.delete("/cart/clear")
def api_clear_cart():
    return clear_cart()


# Confirm Order
@app.post("/order/confirm")
def api_confirm_order():
    try:
        return place_order()
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )