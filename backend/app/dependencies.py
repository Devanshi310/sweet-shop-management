from fastapi import Depends, HTTPException
from fastapi.security import APIKeyHeader
from jose import jwt, JWTError
from .models import User, UserRole
from .db import get_session
from sqlmodel import Session, select

# Correct Header Name
api_key_header = APIKeyHeader(name="Authorization")

SECRET_KEY = "my_super_secret_key_123"
ALGORITHM = "HS256"


# 1️⃣ Extract current user from JWT
def get_current_user(
    token: str = Depends(api_key_header),
    session: Session = Depends(get_session)
):
    try:
        # Remove "Bearer " prefix
        if token.startswith("Bearer "):
            token = token.split(" ", 1)[1]

        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        username: str = payload.get("sub")
        role: str = payload.get("role")

        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token payload")

        # Fetch user from DB
        statement = select(User).where(User.username == username)
        user = session.exec(statement).first()

        if not user:
            raise HTTPException(status_code=401, detail="User not found")

        return user

    except JWTError:
        raise HTTPException(status_code=401, detail="Token is invalid or expired")


# 2️⃣ Admin check
def get_admin_user(current_user: User = Depends(get_current_user)):
    if current_user.role != UserRole.admin:
        raise HTTPException(status_code=403, detail="Admin privileges required")
    return current_user
