import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt

from shared.auth.config import get_auth_settings


def create_access_token(user_id: uuid.UUID, email: str) -> tuple[str, datetime]:
    settings = get_auth_settings()
    expires_at = datetime.now(UTC) + timedelta(minutes=settings.jwt_expiration_minutes)
    payload = {"userId": str(user_id), "email": email, "exp": expires_at}
    token = jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    return token, expires_at


def decode_access_token(token: str) -> dict[str, Any]:
    settings = get_auth_settings()
    return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
