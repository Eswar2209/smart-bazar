from datetime import datetime, timedelta
import bcrypt, jwt
from .config import settings

ALGO = "HS256"


def hash_password(pw: str) -> str:
    return bcrypt.hashpw(pw.encode()[:72], bcrypt.gensalt()).decode()


def verify_password(pw: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(pw.encode()[:72], hashed.encode())
    except ValueError:
        return False


def create_token(user_id: int, typ: str = "access", minutes: int | None = None) -> str:
    exp = datetime.utcnow() + timedelta(minutes=minutes or settings.ACCESS_TOKEN_MINUTES)
    return jwt.encode({"sub": str(user_id), "typ": typ, "exp": exp}, settings.SECRET_KEY, algorithm=ALGO)


def decode_token(token: str, typ: str = "access") -> int | None:
    try:
        data = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGO])
        return int(data["sub"]) if data.get("typ") == typ else None
    except (jwt.PyJWTError, KeyError, ValueError):
        return None
