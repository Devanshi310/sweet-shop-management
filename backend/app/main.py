from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import FileResponse
from fastapi.security import APIKeyHeader
from sqlmodel import Session, select
from .db import create_db_and_tables, get_session
from .models import User, UserRole, Sweet, Order, OrderItem
from .schemas import UserCreate, SweetCreate, SweetUpdate, OrderCreate
from .auth import hash_password, verify_password, create_access_token
from .dependencies import get_current_user, get_admin_user
from .invoice import generate_invoice
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Swagger header fix (lowercase authorization)
api_key_header = APIKeyHeader(name="authorization", auto_error=False)


# Startup
@app.on_event("startup")
def on_startup():
    create_db_and_tables()


# Home
@app.get("/")
def home():
    return {"message": "Sweet Shop Backend Running with DB!"}


# -------------------------------
# AUTHENTICATION
# -------------------------------

@app.post("/register")
def register(user_data: UserCreate, session: Session = Depends(get_session)):
    existing = session.exec(
        select(User).where(User.username == user_data.username)
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Username already taken")

    hashed = hash_password(user_data.password)
    role = UserRole.admin if user_data.username == "admin" else UserRole.user

    new_user = User(username=user_data.username, hashed_password=hashed, role=role)
    session.add(new_user)
    session.commit()
    return {"message": "User registered", "role": new_user.role}


@app.post("/login")
def login(user_data: UserCreate, session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.username == user_data.username)).first()

    if not user or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = create_access_token({"sub": user.username, "role": user.role})
    return {"access_token": token, "token_type": "bearer"}


@app.get("/profile")
def profile(current_user: User = Depends(get_current_user)):
    return {"username": current_user.username, "role": current_user.role}


# -------------------------------
# SWEET MANAGEMENT
# -------------------------------

@app.post("/sweet")
def add_sweet(
    sweet_data: SweetCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    sweet = Sweet(**sweet_data.dict())
    session.add(sweet)
    session.commit()
    session.refresh(sweet)
    return {"message": "Sweet added", "sweet_id": sweet.id}


@app.get("/sweet")
def list_sweets(
    name: str = None,
    category: str = None,
    session: Session = Depends(get_session)
):
    query = select(Sweet)

    if name:
        query = query.where(Sweet.name.contains(name))
    if category:
        query = query.where(Sweet.category.contains(category))

    return session.exec(query).all()


@app.put("/sweet/{sweet_id}")
def update_sweet(
    sweet_id: int,
    sweet_data: SweetUpdate,
    current_user: User = Depends(get_admin_user),
    session: Session = Depends(get_session),
):
    sweet = session.get(Sweet, sweet_id)
    if not sweet:
        raise HTTPException(status_code=404, detail="Sweet not found")

    updates = sweet_data.dict(exclude_unset=True)
    for key, value in updates.items():
        setattr(sweet, key, value)

    session.commit()
    session.refresh(sweet)
    return {"message": "Sweet updated", "sweet": sweet}


@app.delete("/sweet/{sweet_id}")
def delete_sweet(
    sweet_id: int,
    current_user: User = Depends(get_admin_user),
    session: Session = Depends(get_session)
):
    sweet = session.get(Sweet, sweet_id)
    if not sweet:
        raise HTTPException(status_code=404, detail="Sweet not found")

    session.delete(sweet)
    session.commit()
    return {"message": "Sweet deleted"}


# -------------------------------
# ORDER MANAGEMENT
# -------------------------------

@app.post("/order")
def create_order(order_data: OrderCreate, session: Session = Depends(get_session)):
    order = Order(customer_name=order_data.customer_name, total_amount=0)
    session.add(order)
    session.commit()
    session.refresh(order)

    total = 0

    for item in order_data.items:
        sweet = session.get(Sweet, item.sweet_id)
        if not sweet:
            raise HTTPException(status_code=404, detail=f"Sweet {item.sweet_id} not found")

        if sweet.quantity < item.quantity:
            raise HTTPException(status_code=400, detail="Not enough stock")

        sweet.quantity -= item.quantity
        cost = sweet.price * item.quantity
        total += cost

        order_item = OrderItem(
            order_id=order.id,
            sweet_id=sweet.id,
            quantity=item.quantity,
            price=sweet.price
        )
        session.add(order_item)

    order.total_amount = total
    session.commit()
    session.refresh(order)

    return {"order_id": order.id, "total_amount": total}


@app.get("/order/{order_id}")
def get_order(order_id: int,
              current_user: User = Depends(get_admin_user),
              session: Session = Depends(get_session)):

    order = session.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    items = session.exec(select(OrderItem).where(OrderItem.order_id == order_id)).all()

    detailed = []
    for item in items:
        sweet = session.get(Sweet, item.sweet_id)
        detailed.append({
            "sweet_name": sweet.name if sweet else "Deleted Sweet",
            "quantity": item.quantity,
            "price_each": item.price,
            "total_price": item.quantity * item.price
        })

    return {
        "order_id": order.id,
        "customer_name": order.customer_name,
        "total_amount": order.total_amount,
        "items": detailed
    }


@app.get("/order/{order_id}/invoice")
def download_invoice(order_id: int,
                     current_user: User = Depends(get_admin_user),
                     session: Session = Depends(get_session)):

    order = session.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    items = session.exec(select(OrderItem).where(OrderItem.order_id == order_id)).all()

    detailed_items = []
    for item in items:
        sweet = session.get(Sweet, item.sweet_id)
        detailed_items.append({
            "sweet_name": sweet.name if sweet else "Deleted Sweet",
            "quantity": item.quantity,
            "price_each": item.price,
            "total_price": item.quantity * item.price
        })

    filename = f"invoice_{order_id}.pdf"
    filepath = f"./{filename}"

    generate_invoice(order, detailed_items, filepath)

    return FileResponse(filepath, media_type="application/pdf", filename=filename)


# -------------------------------
# ADMIN ROUTES
# -------------------------------

@app.get("/admin/stats")
def admin_stats(
    current_user: User = Depends(get_admin_user),
    session: Session = Depends(get_session)
):
    sweets = session.exec(select(Sweet)).all()

    return {
        "total_sweets": len(sweets),
        "total_quantity": sum(s.quantity for s in sweets),
        "low_stock_items": [
            {"id": s.id, "name": s.name, "quantity": s.quantity}
            for s in sweets if s.quantity < 10
        ]
    }


@app.get("/admin/category/{category_name}")
def sweets_by_category(
    category_name: str,
    current_user: User = Depends(get_admin_user),
    session: Session = Depends(get_session)
):
    return session.exec(
        select(Sweet).where(Sweet.category == category_name)
    ).all()


@app.get("/admin/recent")
def recent_sweets(
    current_user: User = Depends(get_admin_user),
    session: Session = Depends(get_session)
):
    sweets = session.exec(select(Sweet)).all()
    return sorted(sweets, key=lambda s: s.id, reverse=True)[:5]

# ==============================
# ADMIN: LIST ALL ORDERS
# ==============================
@app.get("/orders")
def list_all_orders(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    if current_user.role != UserRole.admin:
        raise HTTPException(status_code=403, detail="Admins only")

    orders = session.exec(select(Order)).all()

    return [
        {
            "id": o.id,
            "customer_name": o.customer_name,
            "total_amount": o.total_amount
        }
        for o in orders
    ]

@app.get("/my-orders")
def my_orders(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    orders = session.exec(
        select(Order).where(Order.customer_name == current_user.username)
    ).all()

    return [
        {
            "id": o.id,
            "customer_name": o.customer_name,
            "total_amount": o.total_amount
        }
        for o in orders
    ]

@app.get("/my-orders")
def my_orders(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    orders = session.exec(
        select(Order).where(Order.user_id == current_user.id)
    ).all()

    return [
        {
            "id": o.id,
            "customer_name": o.customer_name,
            "total_amount": o.total_amount
        }
        for o in orders
    ]


@app.post("/order")
def create_order(
    order_data: OrderCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    order = Order(
        customer_name=order_data.customer_name,
        total_amount=0,
        user_id=current_user.id   # 🔥 IMPORTANT
    )
