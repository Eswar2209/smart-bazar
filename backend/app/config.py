import os, secrets
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _secret() -> str:
    key = os.getenv("SECRET_KEY")
    if key:
        return key
    f = BASE_DIR / ".secret_key"          # dev convenience: persisted random key, never hardcoded
    if f.exists():
        return f.read_text().strip()
    key = secrets.token_hex(32)
    f.write_text(key)
    return key


class Settings:
    SECRET_KEY = _secret()
    DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'smartbazar.db'}")
    CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",") if o.strip()]
    ACCESS_TOKEN_MINUTES = int(os.getenv("ACCESS_TOKEN_MINUTES", "720"))
    ADMIN_NAME = os.getenv("ADMIN_NAME", "Smart Bazar Admin")
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@smartbazar.local").lower()
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")  # if unset a random one is generated and printed once
    DEBUG = os.getenv("DEBUG", "true").lower() == "true"
    UPLOAD_DIR = BASE_DIR / "uploads"


settings = Settings()
settings.UPLOAD_DIR.mkdir(exist_ok=True)
