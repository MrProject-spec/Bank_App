from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field, EmailStr

from ..dependencies import get_pool, get_user_service

router = APIRouter()


@router.get('/users/{user_id}/info')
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

@router.post('/auth/register')
def create_user(user: CreateUser, pool = Depends(get_pool), user_service = Depends(get_user_service)):
    try: 
        with pool.connection() as conn:
            user_service.create_user(conn, user)

         
        return {"message": "User created."}

    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))

