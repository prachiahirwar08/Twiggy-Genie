from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, Text
from backend.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    city = Column(String, nullable=False)
    diet = Column(String, default="veg")
    allergens = Column(Text, default="[]")
    budget = Column(Float, default=500)


class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    city = Column(String, nullable=False)
    cuisine = Column(String, default="")
    rating = Column(Float, default=0)
    is_open = Column(Boolean, default=True)
    description = Column(Text, default="")


class Dish(Base):
    __tablename__ = "dishes"

    id = Column(Integer, primary_key=True, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"))
    name = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    diet = Column(String, default="veg")
    spice_level = Column(Integer, default=1)
    allergens = Column(Text, default="[]")
    prep_time = Column(Integer, default=20)
    jain_friendly = Column(Boolean, default=False)


class CartItem(Base):
    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    dish_id = Column(Integer, ForeignKey("dishes.id"))
    quantity = Column(Integer, default=1)


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    status = Column(String, default="PENDING")
    total = Column(Float, default=0)
    confirmation_id = Column(String, unique=True)
    created_at = Column(String, default="")
    delivery_address = Column(String, default="")