import streamlit as st
import requests
import subprocess
import sys
import time
import os

st.set_page_config(
    page_title="Twiggy Genie",
    page_icon="🍔",
    layout="wide"
)

API = "http://127.0.0.1:8001"

# ================= BACKEND START =================

@st.cache_resource
def start_backend():
    try:
        r = requests.get(f"{API}/health", timeout=2)
        if r.ok:
            return True
    except requests.RequestException:
        pass

    process = subprocess.Popen(
        [
            sys.executable, "-m", "uvicorn",
            "backend.main:app",
            "--host", "127.0.0.1",
            "--port", "8001"
        ],
        cwd=os.path.dirname(os.path.abspath(__file__))
    )

    for _ in range(60):
        if process.poll() is not None:
            return False

        try:
            r = requests.get(f"{API}/health", timeout=1)
            if r.ok:
                return process
        except requests.RequestException:
            pass

        time.sleep(1)

    process.terminate()
    return False


if not start_backend():
    st.error("Backend failed to start. Check the terminal.")
    st.stop()


# ================= API FUNCTIONS =================

def api_get(path, params=None):
    response = requests.get(
        API + path,
        params=params,
        timeout=15
    )
    response.raise_for_status()
    return response.json()


def api_post(path, data=None):
    response = requests.post(
        API + path,
        json=data,
        timeout=15
    )
    response.raise_for_status()
    return response.json()


def api_delete(path):
    response = requests.delete(API + path, timeout=15)
    response.raise_for_status()
    return response.json()


# ================= THEME =================

st.markdown("""
<style>
.stApp {
    background-color: #f4f7f4;
}
.stButton button {
    background-color: #15965c;
    color: white;
    border-radius: 10px;
    border: none;
}
.hero {
    background: linear-gradient(120deg, #087f48, #35b66c);
    padding: 30px;
    border-radius: 18px;
    color: white;
    margin-bottom: 20px;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
    <h1>🍔 Twiggy Genie</h1>
    <h3>AI-Powered Food Ordering</h3>
    <p>Discover restaurants, explore food and order easily.</p>
</div>
""", unsafe_allow_html=True)


# ================= NAVIGATION =================

page = st.sidebar.radio(
    "Navigation",
    ["🏠 Explore", "🔍 Search Food", "🛒 Cart"]
)


# ================= EXPLORE =================

if page == "🏠 Explore":

    restaurants = api_get("/restaurants")
    dishes = api_get("/dishes")

    c1, c2 = st.columns(2)
    c1.metric("Restaurants", len(restaurants))
    c2.metric("Food Items", len(dishes))

    st.subheader("Explore Restaurants")

    search = st.text_input("Search restaurants")

    filtered = [
        r for r in restaurants
        if search.lower() in r.get("name", "").lower()
    ]

    if not filtered:
        st.warning("No restaurants found.")

    for restaurant in filtered:

        rid = restaurant["id"]

        with st.expander(
            "🍽️ " + restaurant.get("name", rid)
        ):

            st.write(
                restaurant.get("cuisine", "Multi Cuisine")
            )

            menu = [
                d for d in dishes
                if d["restaurant_id"] == rid
            ]

            st.write(f"{len(menu)} food items")

            for dish in menu:

                col1, col2 = st.columns([3, 1])

                with col1:
                    st.write("**" + dish["name"] + "**")
                    st.write(f"₹{dish['price']}")

                with col2:
                    if st.button(
                        "Add to Cart",
                        key=f"add_{rid}_{dish['id']}"
                    ):
                        try:
                            api_post("/cart/add", {
                                "dish_id": dish["id"],
                                "quantity": 1
                            })
                            st.success("Added to cart!")
                        except requests.RequestException as e:
                            st.error(str(e))


# ================= SEARCH FOOD =================

elif page == "🔍 Search Food":

    st.subheader("Search Food")

    name = st.text_input("Food name")

    diet = st.selectbox(
        "Food type",
        ["All", "veg", "nonveg"]
    )

    price = st.number_input(
        "Maximum price",
        min_value=1,
        value=500
    )

    if st.button("Search"):

        result = api_get("/search", {
            "name": name,
            "veg_type": "" if diet == "All" else diet,
            "max_price": price
        })

        st.session_state["results"] = result["results"]

    for dish in st.session_state.get("results", []):

        st.write(f"**{dish['name']}** — ₹{dish['price']}")

        if st.button(
            "Add to Cart",
            key=f"search_{dish['id']}"
        ):
            try:
                api_post("/cart/add", {
                    "dish_id": dish["id"],
                    "quantity": 1
                })
                st.success("Added to cart!")
            except requests.RequestException as e:
                st.error(str(e))


# ================= CART =================

elif page == "🛒 Cart":

    st.subheader("Your Shopping Cart")

    cart = api_get("/cart")

    items = cart.get("items", [])

    if not items:
        st.info("Your cart is empty.")

    for item in items:

        st.write(
            f"**{item['name']}** × "
            f"{item['quantity']}"
        )

        st.write(f"₹{item['price']}")

        if st.button(
            "Remove",
            key=f"remove_{item['dish_id']}"
        ):
            api_delete(
                f"/cart/remove/{item['dish_id']}"
            )
            st.rerun()

    st.subheader(f"Total: ₹{cart.get('total', 0)}")

    if items:

        if st.button("Clear Cart"):
            api_delete("/cart/clear")
            st.rerun()

        confirm = st.checkbox("Confirm your order")

        if st.button("Place Order", disabled=not confirm):

            try:
                order = api_post("/order/confirm")

                st.success("Order placed successfully!")

                st.write(
                    "Order ID:",
                    order.get("order_id")
                )

            except requests.RequestException as e:
                st.error(str(e))