import os

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./safewalk.db")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
if ACCESS_TOKEN_EXPIRE_MINUTES <= 0:
    raise RuntimeError("ACCESS_TOKEN_EXPIRE_MINUTES must be positive")


def get_secret_key() -> str:
    secret_key = os.getenv("SECRET_KEY", "").strip()
    if len(secret_key) < 32:
        raise RuntimeError("SECRET_KEY must be configured with at least 32 characters")
    return secret_key
