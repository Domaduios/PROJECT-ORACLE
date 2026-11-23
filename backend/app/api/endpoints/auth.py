"""
Authentication endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.core.database import get_db
from app.core.rate_limit import login_limiter
from app.core.security import create_access_token, get_password_hash, verify_password
from app.models import User
from app.schemas import TokenResponse, UserCreate, UserLogin, UserResponse

router = APIRouter()

# Dummy hash so failed lookups take roughly the same time as real checks.
_DUMMY_HASH = get_password_hash("timing-equaliser-not-a-real-password")


@router.post("/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def signup(user_data: UserCreate, request: Request, db: Session = Depends(get_db)):
    login_limiter.check(request.client.host if request.client else "unknown")
    existing = (
        db.query(User)
        .filter((User.email == user_data.email.lower()) | (User.username == user_data.username))
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Email or username already registered")
    user = User(
        email=user_data.email.lower(),
        username=user_data.username,
        full_name=user_data.full_name,
        hashed_password=get_password_hash(user_data.password),
        is_active=True,
        is_superuser=False,  # never settable from request
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return TokenResponse(access_token=create_access_token(user.id), user=UserResponse.model_validate(user))


@router.post("/login", response_model=TokenResponse)
def login(credentials: UserLogin, request: Request, db: Session = Depends(get_db)):
    login_limiter.check(request.client.host if request.client else "unknown")
    user = db.query(User).filter(User.email == credentials.email.lower()).first()
    password_ok = verify_password(credentials.password, user.hashed_password if user else _DUMMY_HASH)
    if not user or not password_ok:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(status_code=403, detail="User account is inactive")
    return TokenResponse(access_token=create_access_token(user.id), user=UserResponse.model_validate(user))


@router.get("/me", response_model=UserResponse)
def me(current_user: User = Depends(get_current_active_user)):
    return UserResponse.model_validate(current_user)
