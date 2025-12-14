from sqlmodel import SQLModel, Field
from typing import Optional
import enum

# Role of user
class UserRole(str, enum.Enum):
    user = "user"
    admin = "admin"

# User table
class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    hashed_password: str
    role: UserRole = Field(default=UserRole.user)

class Sweet(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    category: str
    price: float
    quantity: int = 0

class Order(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    customer_name: str
    total_amount: float
    user_id: int = Field(foreign_key="user.id")



class OrderItem(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    order_id: int = Field(foreign_key="order.id")
    sweet_id: int = Field(foreign_key="sweet.id")
    quantity: int
    price: float  # price at the time of purchase
