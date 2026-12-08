from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from .database import get_db
from .models import User
from .security import decode_token

bearer = HTTPBearer(auto_error=False)


def _load(creds: HTTPAuthorizationCredentials | None, db: Session) -> User:
    if not creds:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not authenticated")
    uid = decode_token(creds.credentials)
    user = db.get(User, uid) if uid else None
    if not user or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired session")
    return user


def current_customer(creds=Depends(bearer), db: Session = Depends(get_db)) -> User:
    user = _load(creds, db)
    if user.role != "customer":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Customer account required")
    return user


def current_admin(creds=Depends(bearer), db: Session = Depends(get_db)) -> User:
    user = _load(creds, db)
    if user.role != "admin":      # role is read from the database, never trusted from the token
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Administrator access required")
    return user
