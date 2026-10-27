from datetime import UTC, datetime, timedelta

import jwt
from fastapi import Depends, HTTPException, Request
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError

from ..config import load_config
from ..dependencies import get_pool, get_user_service

config = load_config()

SECRET_KEY = config["JWT_SECRET_KEY"]
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def get_token_user_id(
        request: Request, 
        pool=Depends(get_pool),
        user_service=Depends(get_user_service)
        ):
    requested_token = request.cookies.get("jwt_token")
    if not requested_token:
        raise HTTPException(status_code=401, detail="Authentication required.")
    try:
        token_load = jwt.decode(requested_token, SECRET_KEY, algorithms=[ALGORITHM])
    except ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Expired token.")
    except InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")
    user_id = token_load.get("user_id")
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid token.")
    with pool.connection() as conn:
        if not user_service.is_active(conn, user_id):
            raise HTTPException(status_code=401, detail="Invalid token.")

    return user_id


def create_access_token(user_id: int | None) -> str:
    expires = datetime.now(UTC) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = jwt.encode(
        {"user_id": user_id, "exp": expires}, SECRET_KEY, algorithm=ALGORITHM
    )
    return access_token


def get_auth_role(
    pool=Depends(get_pool),
    user_service=Depends(get_user_service),
    authenticated_user_id: int = Depends(get_token_user_id),
    ) -> str:

    try:
        with pool.connection() as conn:
            return user_service.get_role(conn, authenticated_user_id)
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))


def require_admin(role: str = Depends(get_auth_role)) -> None:
    if role != "admin":
        raise HTTPException(status_code=403, detail="Admin only.")
