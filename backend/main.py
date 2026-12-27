from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

import json
import hashlib
import secrets
import base64
import hmac
import time

from datetime import datetime, timedelta
from typing import Optional

from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from backend.database import SessionLocal
from backend.models import Restaurant, Dish, User, CartItem, Order
from backend.schemas import UserRegister, UserLogin


app = FastAPI(
    title="Twiggy Genie",
    description="AI Powered Food Ordering Agent",
    version="2.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


SECRET_KEY = "twiggy-genie-demo-secret-key"
security = HTTPBearer()


# ---------------- DATABASE ----------------

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------------- PASSWORD SECURITY ----------------

def hash_password(password):
    salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000
    ).hex()

    return salt + ":" + hashed


def verify_password(password, stored_password):
    try:
        salt, original_hash = stored_password.split(":")

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt.encode(),
            100000
        ).hex()

        return hmac.compare_digest(new_hash, original_hash)

    except Exception:
        return False


# ---------------- TOKEN SECURITY ----------------

def create_token(user_id):

    expiry = int(time.time()) + 86400

    payload = f"{user_id}:{expiry}"

    signature = hmac.new(
        SECRET_KEY.encode(),
        payload.encode(),
        hashlib.sha256
    ).hexdigest()

    token = base64.urlsafe_b64encode(
        f"{payload}:{signature}".encode()
    ).decode()

    return token


def verify_token(token):

    try:
        decoded = base64.urlsafe_b64decode(
            token.encode()
        ).decode()

        user_id, expiry, signature = decoded.split(":")

        payload = f"{user_id}:{expiry}"

        expected_signature = hmac.new(
            SECRET_KEY.encode(),
            payload.encode(),
            hashlib.sha256
        ).hexdigest()

        if not hmac.compare_digest(
            signature,
            expected_signature
        ):
            return None

        if int(expiry) < int(time.time()):
            return None

        return int(user_id)

    except Exception:
        return None


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):

    user_id = verify_token(credentials.credentials)

    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    return user


# ---------------- HOME ----------------

@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie",
        "status": "Running",
        "version": "2.0"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "database": "connected"
    }


# ---------------- RESTAURANTS ----------------

@app.get("/restaurants")
def search_restaurants(
    city: Optional[str] = None,
    cuisine: Optional[str] = None,
    min_rating: Optional[float] = None,
    db: Session = Depends(get_db)
):

    query = db.query(Restaurant)

    if city:
        query = query.filter(
            Restaurant.city.ilike(f"%{city}%")
        )

    if cuisine:
        query = query.filter(
            Restaurant.cuisine.ilike(f"%{cuisine}%")
        )

    if min_rating is not None:
        query = query.filter(
            Restaurant.rating >= min_rating
        )

    restaurants = query.all()

    return {
        "total": len(restaurants),
        "restaurants": [
            {
                "id": r.id,
                "name": r.name,
                "city": r.city,
                "cuisine": r.cuisine,
                "rating": r.rating,
                "is_open": r.is_open
            }
            for r in restaurants
        ]
    }


# ---------------- RESTAURANT MENU ----------------

@app.get("/restaurants/{restaurant_id}/menu")
def get_menu(
    restaurant_id: int,
    db: Session = Depends(get_db)
):

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id
    ).first()

    if not restaurant:
        raise HTTPException(404, "Restaurant not found")

    dishes = db.query(Dish).filter(
        Dish.restaurant_id == restaurant_id
    ).all()

    return {
        "restaurant": restaurant.name,
        "is_open": restaurant.is_open,
        "total_dishes": len(dishes),
        "menu": [
            {
                "id": d.id,
                "name": d.name,
                "price": d.price,
                "diet": d.diet,
                "spice_level": d.spice_level,
                "jain_friendly": d.jain_friendly
            }
            for d in dishes
        ]
    }


# ---------------- USER REGISTRATION ----------------

@app.post("/register")
def register(
    user_data: UserRegister,
    db: Session = Depends(get_db)
):

    existing_user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if existing_user:
        raise HTTPException(
            400,
            "Email already registered"
        )

    if user_data.diet.lower() not in ["veg", "nonveg", "vegan"]:
        raise HTTPException(400, "Invalid diet preference")

    if user_data.budget <= 0:
        raise HTTPException(400, "Budget must be positive")

    user = User(
        name=user_data.name,
        email=user_data.email,
        password=hash_password(user_data.password),
        city=user_data.city,
        diet=user_data.diet.lower(),
        allergens=json.dumps(user_data.allergens),
        budget=user_data.budget
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "message": "Registration successful",
        "user_id": user.id,
        "name": user.name,
        "email": user.email
    }


# ---------------- USER LOGIN ----------------

@app.post("/login")
def login(
    login_data: UserLogin,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.email == login_data.email
    ).first()

    if not user or not verify_password(
        login_data.password,
        user.password
    ):
        raise HTTPException(
            401,
            "Invalid email or password"
        )

    return {
        "message": "Login successful",
        "access_token": create_token(user.id),
        "token_type": "bearer",
        "user_id": user.id
    }


# ---------------- USER PROFILE ----------------

@app.get("/profile")
def profile(
    user: User = Depends(get_current_user)
):

    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "city": user.city,
        "diet": user.diet,
        "allergens": json.loads(user.allergens or "[]"),
        "budget": user.budget
    }


# ---------------- ADD TO CART ----------------

@app.post("/cart/add")
def add_to_cart(
    dish_id: int,
    quantity: int = 1,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    if quantity < 1:
        raise HTTPException(400, "Quantity must be at least 1")

    dish = db.query(Dish).filter(
        Dish.id == dish_id
    ).first()

    if not dish:
        raise HTTPException(404, "Dish not found")

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == dish.restaurant_id
    ).first()

    if not restaurant or not restaurant.is_open:
        raise HTTPException(400, "Restaurant is closed")

    if user.diet in ["veg", "vegan"] and dish.diet == "nonveg":
        raise HTTPException(400, "Non-vegetarian dish not allowed")

    user_allergens = set(
        json.loads(user.allergens or "[]")
    )

    dish_allergens = set(
        json.loads(dish.allergens or "[]")
    )

    if user_allergens.intersection(dish_allergens):
        raise HTTPException(400, "Dish contains your allergen")

    cart_items = db.query(CartItem).filter(
        CartItem.user_id == user.id
    ).all()

    current_total = 0

    for item in cart_items:
        existing_dish = db.query(Dish).filter(
            Dish.id == item.dish_id
        ).first()

        if existing_dish:
            current_total += existing_dish.price * item.quantity

    new_total = current_total + dish.price * quantity

    if new_total > user.budget:
        raise HTTPException(
            400,
            f"Budget exceeded. Your budget is Rs. {user.budget}"
        )

    existing_item = db.query(CartItem).filter(
        CartItem.user_id == user.id,
        CartItem.dish_id == dish_id
    ).first()

    if existing_item:
        existing_item.quantity += quantity
    else:
        db.add(
            CartItem(
                user_id=user.id,
                dish_id=dish_id,
                quantity=quantity
            )
        )

    db.commit()

    return {
        "message": "Item added to cart",
        "dish": dish.name,
        "quantity": quantity,
        "cart_total": new_total
    }


# ---------------- VIEW CART ----------------

@app.get("/cart")
def view_cart(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    items = db.query(CartItem).filter(
        CartItem.user_id == user.id
    ).all()

    result = []
    total = 0

    for item in items:

        dish = db.query(Dish).filter(
            Dish.id == item.dish_id
        ).first()

        if not dish:
            continue

        subtotal = dish.price * item.quantity
        total += subtotal

        result.append({
            "item_id": item.id,
            "dish_id": dish.id,
            "dish_name": dish.name,
            "price": dish.price,
            "quantity": item.quantity,
            "subtotal": subtotal
        })

    return {
        "user_id": user.id,
        "items": result,
        "total_items": len(result),
        "total_amount": total
    }


# ---------------- REMOVE CART ITEM ----------------

@app.delete("/cart/{item_id}")
def remove_cart_item(
    item_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    item = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.user_id == user.id
    ).first()

    if not item:
        raise HTTPException(404, "Cart item not found")

    db.delete(item)
    db.commit()

    return {
        "message": "Cart item removed successfully"
    }


# ---------------- ORDER PREVIEW ----------------

@app.post("/orders/preview")
def preview_order(
    delivery_address: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    if not delivery_address.strip():
        raise HTTPException(400, "Delivery address is required")

    cart_items = db.query(CartItem).filter(
        CartItem.user_id == user.id
    ).all()

    if not cart_items:
        raise HTTPException(400, "Your cart is empty")

    order_total = 0
    order_details = []

    for item in cart_items:

        dish = db.query(Dish).filter(
            Dish.id == item.dish_id
        ).first()

        if not dish:
            raise HTTPException(400, "A cart dish no longer exists")

        restaurant = db.query(Restaurant).filter(
            Restaurant.id == dish.restaurant_id
        ).first()

        if not restaurant or not restaurant.is_open:
            raise HTTPException(
                400,
                f"Restaurant for {dish.name} is closed"
            )

        if user.diet in ["veg", "vegan"] and dish.diet == "nonveg":
            raise HTTPException(400, "Diet restriction violated")

        user_allergens = set(
            json.loads(user.allergens or "[]")
        )

        dish_allergens = set(
            json.loads(dish.allergens or "[]")
        )

        if user_allergens.intersection(dish_allergens):
            raise HTTPException(
                400,
                f"Allergen detected in {dish.name}"
            )

        subtotal = dish.price * item.quantity
        order_total += subtotal

        order_details.append({
            "dish": dish.name,
            "quantity": item.quantity,
            "price": dish.price,
            "subtotal": subtotal
        })

    if order_total > user.budget:
        raise HTTPException(400, "Your budget has been exceeded")

    if order_total > 2000:
        raise HTTPException(
            400,
            "Order exceeds Rs. 2000. Please review and reduce the order before proceeding."
        )

    # Remove old unused previews
    old_previews = db.query(Order).filter(
        Order.user_id == user.id,
        Order.status == "PREVIEW"
    ).all()

    for old in old_previews:
        db.delete(old)

    confirmation_id = secrets.token_urlsafe(24)

    order = Order(
        user_id=user.id,
        status="PREVIEW",
        total=order_total,
        confirmation_id=confirmation_id,
        created_at=datetime.utcnow().isoformat(),
        delivery_address=delivery_address
    )

    db.add(order)
    db.commit()
    db.refresh(order)

    return {
        "message": "Order preview generated",
        "order_id": order.id,
        "confirmation_id": confirmation_id,
        "expires_in_minutes": 10,
        "items": order_details,
        "total_amount": order_total,
        "delivery_address": delivery_address,
        "confirmation_required": True,
        "instruction": "Call place order with this confirmation_id only after user approval."
    }


# ---------------- PLACE ORDER ----------------

@app.post("/orders/place")
def place_order(
    confirmation_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    order = db.query(Order).filter(
        Order.confirmation_id == confirmation_id,
        Order.user_id == user.id,
        Order.status == "PREVIEW"
    ).first()

    if not order:
        raise HTTPException(
            400,
            "Invalid confirmation ID or order already processed"
        )

    try:
        created_at = datetime.fromisoformat(order.created_at)
    except (ValueError, TypeError):
        raise HTTPException(400, "Invalid order preview")

    if datetime.utcnow() - created_at > timedelta(minutes=10):
        order.status = "EXPIRED"
        db.commit()
        raise HTTPException(
            400,
            "Order preview expired. Please create a new preview."
        )

    cart_items = db.query(CartItem).filter(
        CartItem.user_id == user.id
    ).all()

    if not cart_items:
        raise HTTPException(400, "Your cart is empty")

    order.status = "PLACED"

    for item in cart_items:
        db.delete(item)

    db.commit()
    db.refresh(order)

    return {
        "message": "Order placed successfully",
        "order_id": order.id,
        "status": order.status,
        "total": order.total,
        "delivery_address": order.delivery_address
    }


# ---------------- TRACK ORDER ----------------

@app.get("/orders/track/{order_id}")
def track_order(
    order_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == user.id
    ).first()

    if not order:
        raise HTTPException(404, "Order not found")

    return {
        "order_id": order.id,
        "status": order.status,
        "total": order.total,
        "delivery_address": order.delivery_address,
        "created_at": order.created_at
    }


# ---------------- CANCEL ORDER ----------------

@app.post("/orders/cancel/{order_id}")
def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == user.id
    ).first()

    if not order:
        raise HTTPException(404, "Order not found")

    if order.status != "PLACED":
        raise HTTPException(
            400,
            "Only placed orders can be cancelled"
        )

    order.status = "CANCELLED"

    db.commit()

    return {
        "message": "Order cancelled successfully",
        "order_id": order.id,
        "status": order.status
    }
from backend.chat_routes import router as chat_router

app.include_router(chat_router)
app.mount(
    "/static",
    StaticFiles(directory="frontend/static"),
    name="static"
)

@app.get("/chat-ui")
async def chat_ui():
    return FileResponse("frontend/templates/chat.html")