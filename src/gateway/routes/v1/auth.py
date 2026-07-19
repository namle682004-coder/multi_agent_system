from datetime import datetime
"""Authentication routes - Register, Login, Refresh"""

from fastapi import APIRouter, HTTPException, Depends, status
from datetime import timedelta
from pydantic import BaseModel, EmailStr

from src.core.security import (
    hash_password,
    verify_password,
    validate_password_strength,
    create_access_token,
    create_refresh_token,
    verify_refresh_token,
)
from src.infrastructure.database.mongodb import MongoDBDatabase
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/v1/auth", tags=["auth"])


# === Schemas ===
class UserRegister(BaseModel):
    email: EmailStr
    name: str
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = 1800


class RefreshRequest(BaseModel):
    refresh_token: str


# === Database ===
async def get_db():
    db = MongoDBDatabase()
    await db.connect()
    return db


# === Routes ===
@router.post("/register", response_model=TokenResponse)
async def register(user: UserRegister, db: MongoDBDatabase = Depends(get_db)):
    """Register new user and return tokens"""
    
    # 1. Validate password strength
    is_valid, msg = validate_password_strength(user.password)
    if not is_valid:
        raise HTTPException(status_code=400, detail=msg)
    
    # 2. Check if user exists
    existing = await db.find_one("users", {"email": user.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # 3. Hash password
    hashed = hash_password(user.password)
    
    # 4. Create user
    user_data = {
        "email": user.email,
        "name": user.name,
        "password_hash": hashed,
        "role": "user",
        "status": "active",
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
    }
    user_id = await db.insert_one("users", user_data)
    
    logger.info(f"User registered: {user.email}")
    
    # 5. Generate tokens
    token_data = {"sub": user_id, "email": user.email, "role": "user"}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=1800
    )


@router.post("/login", response_model=TokenResponse)
async def login(user: UserLogin, db: MongoDBDatabase = Depends(get_db)):
    """Login user and return tokens"""
    
    # 1. Find user
    existing = await db.find_one("users", {"email": user.email})
    if not existing:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    # 2. Verify password
    if not verify_password(user.password, existing.get("password_hash", "")):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    # 3. Check status
    if existing.get("status") != "active":
        raise HTTPException(status_code=403, detail="Account is inactive")
    
    logger.info(f"User logged in: {user.email}")
    
    # 4. Generate tokens
    token_data = {"sub": str(existing["_id"]), "email": user.email, "role": existing.get("role", "user")}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=1800
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh(request: RefreshRequest):
    """Refresh access token using refresh token"""
    
    try:
        payload = verify_refresh_token(request.refresh_token)
        email = payload.get("email")
        role = payload.get("role", "user")
        sub = payload.get("sub")
        
        if not email or not sub:
            raise HTTPException(status_code=401, detail="Invalid token")
        
        token_data = {"sub": sub, "email": email, "role": role}
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=1800
        )
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
