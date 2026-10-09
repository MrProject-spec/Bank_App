from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field, EmailStr

from ..dependencies import get_pool, get_user_service

from ..core.security import create_access_token 

router = APIRouter()


@router.get('/api/users/{user_id}/info')
def get_info(user_id, pool = Depends(get_pool), user_service = Depends(get_user_service)):
    try:
        with pool.connection() as conn:
            user_info = user_service.get_info(conn , user_id)

        return user_info

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))



class CreateUser(BaseModel):
    name: str = Field(max_length=100)
    email: EmailStr = Field(max_length=255)
    password: str 

@router.post('/api/auth/register')
def create_user(user: CreateUser, pool = Depends(get_pool), user_service = Depends(get_user_service)):
    try: 
        with pool.connection() as conn:
            user_service.create_user(conn, user)

         
        return {"message": "User created."}

    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


class LoginUser(BaseModel):
    email: EmailStr = Field(max_length=255)
    password: str 

@router.post('/api/auth/login')
def login_user(login: LoginUser, pool = Depends(get_pool), user_service = Depends(get_user_service)):
    try:
        with pool.connection() as conn:
            temp_user_info = user_service.login_auth(conn, login)
        
        access_token = create_access_token(temp_user_info['user_id'])
        return {'message': 'Login successful.','access_token' : access_token}
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    