from fastapi import HTTPException, Request
from datetime import datetime, timedelta, timezone
import os
import jwt
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError


from ..config import load_config

config = load_config()

SECRET_KEY = config['JWT_SECRET_KEY']
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def get_token_user_id(request: Request):
    requested_token = request.cookies.get('jwt_token')

    if not requested_token:
        raise HTTPException(status_code=401, detail='Authentication required')
    
    try:
        token_load = jwt.decode(requested_token, SECRET_KEY, algorithms=[ALGORITHM])
        
    except ExpiredSignatureError:
        raise HTTPException(status_code=401, detail='Expired token.')
    
    except InvalidTokenError:
        raise HTTPException(status_code=401, detail='Invalid token.')
    user_id = token_load.get("user_id")
    if user_id is None:
        raise HTTPException(status_code=401, detail='Invalid token.')
    
    return user_id



def create_access_token(user_id: int) -> str:
    expires = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = jwt.encode({'user_id': user_id, 'exp' : expires}, SECRET_KEY, algorithm=ALGORITHM)
    return access_token

