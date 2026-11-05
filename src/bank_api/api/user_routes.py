from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel, EmailStr, Field

from bank_api.api.limiter import limiter, local_limiter
from bank_api.core.security import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    create_access_token,
    get_token_user_id,
)
from bank_api.dependencies import get_session, get_user_service

router = APIRouter()


@router.get("/")
@local_limiter.limit("20/minute")
def root_page(
    request: Request,
):
    return "Welcome to my page."


@router.get("/api/user/me")
@limiter.limit("10/minute")
def get_info(
    request: Request,
    authenticated_user_id: int = Depends(get_token_user_id),
    session=Depends(get_session),
    user_service=Depends(get_user_service),
):
    return user_service.get_info(session, authenticated_user_id)


class CreateUser(BaseModel):
    name: str = Field(max_length=100)
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=8)


@router.post("/api/user/register")
@limiter.limit("5/minute")
def create_user(
    request: Request,
    user: CreateUser,
    session=Depends(get_session),
    user_service=Depends(get_user_service),
):
    user_service.create_user(session, user.name, user.email, user.password)
    return {"message": "User created."}


class LoginUser(BaseModel):
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=8)


@router.post("/api/user/auth/login")
@limiter.limit("3/minute")
def login_user(
    request: Request,
    response: Response,
    login: LoginUser,
    session=Depends(get_session),
    user_service=Depends(get_user_service),
):
    temp_user_info = user_service.login_auth(session, login.email, login.password)
    access_token = create_access_token(temp_user_info["user_id"])
    response.set_cookie(
        key="jwt_token",
        value=access_token,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )  # Use secure HTTPS, now false
    return {"message": "Login successful."}


@router.post("/api/user/auth/logout")
@limiter.limit("10/minute")
def logout_user(request: Request, response: Response):
    response.delete_cookie(key="jwt_token", httponly=True, secure=True, samesite="lax")
    return {"message": "Logout successful."}
