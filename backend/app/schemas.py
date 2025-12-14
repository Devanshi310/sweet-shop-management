from pydantic import BaseModel
from sqlmodel import SQLModel , Field
from typing import Optional
from typing import List

class UserCreate(BaseModel):
    username: str
    password: str

class SweetCreate(BaseModel):
    name: str
    category: str
    price: float
    quantity: int

class SweetUpdate(SQLModel):
    name: Optional[str] = None
    category: Optional[str] = None
    price: Optional[float] = None
    quantity: Optional[int] = None

class OrderItemCreate(BaseModel):
    sweet_id: int
    quantity: int

class OrderCreate(BaseModel):
    customer_name: str
    items: List[OrderItemCreate]