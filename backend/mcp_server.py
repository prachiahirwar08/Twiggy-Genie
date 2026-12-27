
from fastmcp import FastMCP
from backend.database import SessionLocal
from backend.models import Restaurant, Dish, User, CartItem, Order
import json
import secrets
from datetime import datetime, timedelta

mcp = FastMCP("Twiggy Genie")


@mcp.tool
def search_restaurants(city: str, cuisine: str = "", min_rating: float = 0):
    """Search restaurants by city, cuisine and rating."""
    db = SessionLocal()
    try:
        query = db.query(Restaurant).filter(Restaurant.city.ilike(f"%{city}%"))
        if cuisine:
            query = query.filter(Restaurant.cuisine.ilike(f"%{cuisine}%"))
        query = query.filter(Restaurant.rating >= min_rating)

        return [
            {
                "id": r.id,
                "name": r.name,
                "city": r.city,
                "cuisine": r.cuisine,
                "rating": r.rating,
                "is_open": r.is_open
            }
            for r in query.all()
        ]
    finally:
        db.close()


@mcp.tool
def get_menu(restaurant_id: int):
    """Get menu of a restaurant."""
    db = SessionLocal()
    try:
        restaurant = db.query(Restaurant).filter(
            Restaurant.id == restaurant_id
        ).first()

        if not restaurant:
            return {"error": "Restaurant not found"}

        dishes = db.query(Dish).filter(
            Dish.restaurant_id == restaurant_id
        ).all()

        return {
            "restaurant": restaurant.name,
            "is_open": restaurant.is_open,
            "menu": [
                {
                    "id": d.id,
                    "name": d.name,
                    "price": d.price,
                    "diet": d.diet,
                    "allergens": d.allergens
                }
                for d in dishes
            ]
        }
    finally:
        db.close()


@mcp.tool
def view_cart(user_id: int):
    """View user's shopping cart."""
    db = SessionLocal()
    try:
        items = db.query(CartItem).filter(
            CartItem.user_id == user_id
        ).all()

        result = []
        total = 0

        for item in items:
            dish = db.query(Dish).filter(
                Dish.id == item.dish_id
            ).first()

            if dish:
                subtotal = dish.price * item.quantity
                total += subtotal

                result.append({
                    "dish": dish.name,
                    "quantity": item.quantity,
                    "price": dish.price,
                    "subtotal": subtotal
                })

        return {"items": result, "total": total}
    finally:
        db.close()


@mcp.tool
def add_to_cart(user_id: int, dish_id: int, quantity: int = 1):
    """Add a dish to user's cart."""
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        dish = db.query(Dish).filter(Dish.id == dish_id).first()

        if not user or not dish:
            return {"error": "User or dish not found"}

        restaurant = db.query(Restaurant).filter(
            Restaurant.id == dish.restaurant_id
        ).first()

        if not restaurant or not restaurant.is_open:
            return {"error": "Restaurant is closed"}

        if quantity < 1:
            return {"error": "Quantity must be at least 1"}

        cart_item = db.query(CartItem).filter(
            CartItem.user_id == user_id,
            CartItem.dish_id == dish_id
        ).first()

        if cart_item:
            cart_item.quantity += quantity
        else:
            db.add(CartItem(
                user_id=user_id,
                dish_id=dish_id,
                quantity=quantity
            ))

        db.commit()

        return {
            "message": "Added to cart",
            "dish": dish.name,
            "quantity": quantity
        }
    finally:
        db.close()


@mcp.tool
def preview_order(user_id: int, delivery_address: str):
    """Preview cart and generate order confirmation ID."""
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()

        if not user:
            return {"error": "User not found"}

        items = db.query(CartItem).filter(
            CartItem.user_id == user_id
        ).all()

        if not items:
            return {"error": "Cart is empty"}

        total = 0
        order_items = []

        for item in items:
            dish = db.query(Dish).filter(
                Dish.id == item.dish_id
            ).first()

            if dish:
                subtotal = dish.price * item.quantity
                total += subtotal

                order_items.append({
                    "dish": dish.name,
                    "quantity": item.quantity,
                    "subtotal": subtotal
                })

        if total > user.budget:
            return {"error": "Order exceeds your budget"}

        if total > 2000:
            return {
                "warning": "Order exceeds ₹2000. Ask user for extra confirmation."
            }

        confirmation_id = secrets.token_urlsafe(24)

        order = Order(
            user_id=user_id,
            status="PREVIEW",
            total=total,
            confirmation_id=confirmation_id,
            created_at=datetime.utcnow().isoformat(),
            delivery_address=delivery_address
        )

        db.add(order)
        db.commit()

        return {
            "items": order_items,
            "total": total,
            "confirmation_id": confirmation_id,
            "expires_in_minutes": 10,
            "confirmation_required": True
        }
    finally:
        db.close()


@mcp.tool
def place_order(user_id: int, confirmation_id: str):
    """Place order only after valid preview confirmation."""
    db = SessionLocal()
    try:
        order = db.query(Order).filter(
            Order.user_id == user_id,
            Order.confirmation_id == confirmation_id,
            Order.status == "PREVIEW"
        ).first()

        if not order:
            return {"error": "Invalid confirmation ID"}

        created = datetime.fromisoformat(order.created_at)

        if datetime.utcnow() - created > timedelta(minutes=10):
            return {"error": "Confirmation expired. Preview again."}

        order.status = "PLACED"

        db.query(CartItem).filter(
            CartItem.user_id == user_id
        ).delete()

        db.commit()

        return {
            "message": "Order placed",
            "order_id": order.id,
            "status": order.status,
            "total": order.total
        }
    finally:
        db.close()


@mcp.tool
def track_order(user_id: int, order_id: int):
    """Track order status."""
    db = SessionLocal()
    try:
        order = db.query(Order).filter(
            Order.id == order_id,
            Order.user_id == user_id
        ).first()

        if not order:
            return {"error": "Order not found"}

        return {
            "order_id": order.id,
            "status": order.status,
            "total": order.total
        }
    finally:
        db.close()


@mcp.tool
def cancel_order(user_id: int, order_id: int):
    """Cancel a placed order."""
    db = SessionLocal()
    try:
        order = db.query(Order).filter(
            Order.id == order_id,
            Order.user_id == user_id
        ).first()

        if not order:
            return {"error": "Order not found"}

        if order.status != "PLACED":
            return {"error": "Only placed orders can be cancelled"}

        order.status = "CANCELLED"
        db.commit()

        return {
            "message": "Order cancelled",
            "order_id": order.id,
            "status": order.status
        }
    finally:
        db.close()


if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="127.0.0.1",
        port=8001,
        path="/mcp"
    )