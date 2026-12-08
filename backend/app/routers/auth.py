from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User
from ..schemas import RegisterIn, LoginIn, ForgotIn, ResetIn, UserOut
from ..security import hash_password, verify_password, create_token, decode_token
from ..config import settings

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


def _login(db: Session, data: LoginIn, role: str):
    user = db.scalar(select(User).where(User.email == data.email))
    # same error for unknown user / wrong password / wrong portal -> no account enumeration
    if not user or user.role != role or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Incorrect email or password")
    if not user.is_active:
        raise HTTPException(403, "This account has been disabled. Please contact support.")
    return {"access_token": create_token(user.id), "token_type": "bearer", "user": UserOut.model_validate(user)}


@router.post("/register", status_code=201)
def register(data: RegisterIn, db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.email == data.email)):
        raise HTTPException(409, "An account with this email already exists")
    user = User(name=data.name.strip(), email=data.email, phone=data.phone, password_hash=hash_password(data.password), role="customer")
    db.add(user); db.commit()
    return {"access_token": create_token(user.id), "token_type": "bearer", "user": UserOut.model_validate(user)}


@router.post("/login")
def customer_login(data: LoginIn, db: Session = Depends(get_db)):
    return _login(db, data, "customer")


@router.post("/admin/login")
def admin_login(data: LoginIn, db: Session = Depends(get_db)):
    return _login(db, data, "admin")


@router.post("/forgot-password")
def forgot_password(data: ForgotIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email, User.role == "customer"))
    if user:
        token = create_token(user.id, typ="reset", minutes=15)
        # No email service is configured. In DEBUG mode the reset link is printed on the server console.
        if settings.DEBUG:
            print(f"\n[DEV] Password reset link for {user.email}: http://localhost:5173/forgot-password?token={token}\n")
    return {"message": "If an account exists for that email, a password reset link has been sent."}


@router.post("/reset-password")
def reset_password(data: ResetIn, db: Session = Depends(get_db)):
    uid = decode_token(data.token, typ="reset")
    user = db.get(User, uid) if uid else None
    if not user or user.role != "customer":
        raise HTTPException(400, "This reset link is invalid or has expired")
    user.password_hash = hash_password(data.password)
    db.commit()
    return {"message": "Password updated. You can now log in."}
