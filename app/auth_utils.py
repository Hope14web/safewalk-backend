from datetime import datetime, timedelta, timezone
from uuid import UUID

from jose import JWTError, jwt

from app.config import ACCESS_TOKEN_EXPIRE_MINUTES, get_secret_key

ALGORITHM = "HS256"


def create_access_token(subject: UUID) -> str:
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode(
        {"sub": str(subject), "exp": expires_at},
        get_secret_key(),
        algorithm=ALGORITHM,
    )


def decode_access_token(token: str) -> UUID:
    claims = jwt.decode(token, get_secret_key(), algorithms=[ALGORITHM])
    subject = claims.get("sub")
    if not isinstance(subject, str) or "exp" not in claims:
        raise JWTError("Token is missing required claims")
    try:
        return UUID(subject)
    except ValueError as exc:
        raise JWTError("Token subject is invalid") from exc
