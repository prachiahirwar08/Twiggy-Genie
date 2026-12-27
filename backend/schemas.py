
from pydantic import BaseModel, Field
from typing import List

class UserRegister(BaseModel):
    name: str
    email: str
    password: str = Field(min_length=6)
    city: str
    diet: str = "veg"
    allergens: List[str] = []
    budget: float = 500

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    city: str
    diet: str
    allergens: List[str]
    budget: float
class UserLogin(BaseModel):
    email: str
    password: str