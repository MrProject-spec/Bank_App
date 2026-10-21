from fastapi import APIRouter, HTTPException, Depends, Response, Request
from pydantic import BaseModel, Field, EmailStr

from lec_4_api.core.security import create_access_token, get_token_user_id
from lec_4_api.core.security import ACCESS_TOKEN_EXPIRE_MINUTES

from lec_4_api.dependencies import get_pool, get_user_service

from lec_4_api.api.limiter import limiter

router  = APIRouter()

@router.get('/api/users/me')
@limiter.limit('10/minute')
def get_info(
    request: Request,
    authenticated_user_id: int = Depends(get_token_user_id), 
    pool = Depends(get_pool), 
    user_service = Depends(get_user_service)
    ):

    try:
        with pool.connection() as conn:
            user_info = user_service.get_info(conn , authenticated_user_id)
        return user_info

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))



class CreateUser(BaseModel):
    name: str = Field(max_length=100)
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=8)

@router.post('/api/auth/register')
@limiter.limit('5/minute')
def create_user(
    request: Request,
    user: CreateUser, 
    pool = Depends(get_pool), 
    user_service = Depends(get_user_service)
    ):

    try: 
        with pool.connection() as conn:
            user_service.create_user(conn, user.name, user.email, user.password)     
        return {'message': 'User created.'}
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


class LoginUser(BaseModel):
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=8)

@router.post('/api/auth/login')
@limiter.limit('3/minute')
def login_user(
    request: Request,
    response: Response, 
    login: LoginUser, 
    pool = Depends(get_pool), 
    user_service = Depends(get_user_service)
    ):

    try:
        with pool.connection() as conn:
            temp_user_info = user_service.login_auth(conn, login.email, login.password)
        access_token = create_access_token(temp_user_info['user_id'])
        response.set_cookie(key='jwt_token', value=access_token, httponly=True, secure=True, samesite="lax", max_age= ACCESS_TOKEN_EXPIRE_MINUTES * 60) # Use secure HTTPS, now false 
        return {'message': 'Login successful.'}
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.post('/api/auth/logout')
@limiter.limit('10/minute')
def logout_user(request: Request, response: Response):
    response.delete_cookie(key='jwt_token', httponly=True, secure=True, samesite="lax")
    return {'message': 'Logout successful.'}

