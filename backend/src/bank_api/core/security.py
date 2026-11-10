from datetime import UTC, datetime, timedelta

import jwt
from fastapi import Depends, Request
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError

from bank_api.config import load_config
from bank_api.core.error_handler import (
    AdminRequired,
    AuthRequired,
    ExpiredSignature,
    InvalidToken,
    UserNotFound,
)
from bank_api.dependencies import get_session, get_user_service

config = load_config()

SECRET_KEY = config["JWT_SECRET_KEY"]
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
INVALID_TOKEN = "Invalid token."


def get_token_user_id(
    request: Request,
    session=Depends(get_session),
    user_service=Depends(get_user_service),
):
    requested_token = request.cookies.get("jwt_token")
    if not requested_token:
        raise AuthRequired("Authentication required.")
    try:
        token_load = jwt.decode(requested_token, SECRET_KEY, algorithms=[ALGORITHM])
    except ExpiredSignatureError as e:
        raise ExpiredSignature("Expired token.") from e
    except InvalidTokenError as e:
        raise InvalidToken(INVALID_TOKEN) from e
    user_id = token_load.get("user_id")
    if user_id is None:
        raise InvalidToken(INVALID_TOKEN)
    if not user_service.is_active(session, user_id):
        raise InvalidToken(INVALID_TOKEN)

    return user_id


def create_access_token(user_id: int | None) -> str:
    expires = datetime.now(UTC) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = jwt.encode(
        {"user_id": user_id, "exp": expires}, SECRET_KEY, algorithm=ALGORITHM
    )
    return access_token


def get_auth_role(
    session=Depends(get_session),
    user_service=Depends(get_user_service),
    authenticated_user_id: int = Depends(get_token_user_id),
) -> str:
    try:
        return user_service.get_role(session, authenticated_user_id)
    except UserNotFound:
        raise InvalidToken(
            "Invalid token."
        ) from None  # Error will chain to diferent error so someone does not know that user is not found


def require_admin(role: str = Depends(get_auth_role)) -> None:
    if role != "admin":
        raise AdminRequired("Admin only.")
