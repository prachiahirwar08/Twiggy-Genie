import asyncio
import json
import re
from fastmcp import Client


async def call_mcp_tool(tool_name, arguments):
    try:
        async with Client("http://127.0.0.1:8001/mcp") as client:
            result = await client.call_tool(tool_name, arguments)

            output = []

            for item in result.content:
                if hasattr(item, "text"):
                    output.append(item.text)

            return "\n".join(output)

    except Exception as e:
        return f"MCP Error: {str(e)}"


async def genie_chat(message, user_id=2):

    msg = message.lower().strip()

    # ADD TO CART
    if "add" in msg and "cart" in msg:

        match = re.search(r"dish\s*(\d+)", msg)

        if match:
            dish_id = int(match.group(1))

            result = await call_mcp_tool(
                "add_to_cart",
                {
                    "user_id": user_id,
                    "dish_id": dish_id,
                    "quantity": 1
                }
            )

            return f"🛒 Cart Update:\n{result}"

        return "Please specify dish ID. Example: add dish 1 to cart"

    # ORDER PREVIEW
    if "preview order" in msg or "checkout" in msg:

        result = await call_mcp_tool(
            "preview_order",
            {
                "user_id": user_id,
                "delivery_address": "Bengaluru"
            }
        )

        return (
            "🧾 Order Preview:\n"
            f"{result}\n\n"
            "If the preview is correct, use the confirmation ID "
            "to place your order."
        )

    # PLACE ORDER
    if "place order" in msg or "confirm order" in msg:

        match = re.search(
            r"(?:place order|confirm order)\s+([a-zA-Z0-9_-]+)",
            msg
        )

        if match:
            confirmation_id = match.group(1)

            result = await call_mcp_tool(
                "place_order",
                {
                    "user_id": user_id,
                    "confirmation_id": confirmation_id
                }
            )

            return f"✅ Order Result:\n{result}"

        return (
            "Please provide your confirmation ID.\n"
            "Example: place order CONFIRMATION_ID"
        )

    # MENU
    if any(word in msg for word in ["menu", "menyu", "meny", "मेन्यू"]):

        result = await call_mcp_tool(
            "get_menu",
            {"restaurant_id": 1}
        )

        try:
            data = json.loads(result)

            dishes = data.get("dishes", data) if isinstance(data, dict) else data

            if isinstance(dishes, list):
                reply = "📋 Menu: Chaat Hub 1\n\n"

                for dish in dishes:
                    reply += (
                        f"🍽️ {dish.get('name', 'Dish')}\n"
                        f"Dish ID: {dish.get('id', '-')}\n"
                        f"Price: ₹{dish.get('price', 0)}\n"
                        f"Diet: {dish.get('diet', 'veg')}\n\n"
                    )

                return reply

        except Exception:
            pass

        return result

    # RESTAURANT SEARCH
    if any(word in msg for word in [
        "restaurant", "restaurants", "food",
        "खाना", "खाने", "रेस्टोरेंट"
    ]):

        result = await call_mcp_tool(
            "search_restaurants",
            {
                "city": "Bengaluru",
                "cuisine": "",
                "min_rating": 0
            }
        )

        try:
            restaurants = json.loads(result)

            if isinstance(restaurants, list):
                reply = "🍴 Restaurants in Bengaluru:\n\n"

                for restaurant in restaurants:
                    if restaurant.get("is_open", True):
                        reply += (
                            f"🏪 {restaurant.get('name')}\n"
                            f"Cuisine: {restaurant.get('cuisine')}\n"
                            f"Rating: {restaurant.get('rating')}\n\n"
                        )

                return reply

        except Exception:
            pass

        return result

    # VIEW CART
    if any(word in msg for word in ["cart", "कार्ट"]):

        result = await call_mcp_tool(
            "view_cart",
            {"user_id": user_id}
        )

        return f"🛒 Your Cart:\n{result}"

    # TRACK ORDER
    if "track" in msg or "order status" in msg:

        match = re.search(r"order\s*(?:id)?\s*(\d+)", msg)

        if match:
            order_id = int(match.group(1))

            return await call_mcp_tool(
                "track_order",
                {
                    "user_id": user_id,
                    "order_id": order_id
                }
            )

        return "Please provide Order ID. Example: track order 1"

    # CANCEL ORDER
    if "cancel" in msg and "order" in msg:

        match = re.search(r"order\s*(?:id)?\s*(\d+)", msg)

        if match:
            order_id = int(match.group(1))

            return await call_mcp_tool(
                "cancel_order",
                {
                    "user_id": user_id,
                    "order_id": order_id
                }
            )

        return "Please provide Order ID. Example: cancel order 1"

    # GREETING
    if any(word in msg for word in ["hi", "hello", "hey"]):

        return (
            "👋 Hello! Welcome to Twiggy Genie.\n"
            "I can help you find restaurants, see menus, "
            "add food to cart and manage orders."
        )

    # DEFAULT
    return (
        "🌿 I'm Twiggy Genie!\n\n"
        "Try these commands:\n"
        "• Find restaurants\n"
        "• Show menu\n"
        "• Add dish 1 to cart\n"
        "• Cart\n"
        "• Preview order\n"
        "• Place order CONFIRMATION_ID\n"
        "• Track order 1\n"
        "• Cancel order 1"
    )