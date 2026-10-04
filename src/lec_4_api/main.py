from .db.database import create_pool
from .config import load_config
from .repositories.users_repository import UserRepository
from .repositories.account_repository import AccountRepository, AccountNotFound, WithdrawFail

from .services.user_services import UserServices
from .services.account_services import AccountServices

from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, EmailStr, Field
from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
import subprocess
import os

# When testing, have both db create and db set
@asynccontextmanager
async def my_startup(bank_app: FastAPI):
    # START UP / when cleaning and reseting db
    #db_create()
    #db_set_test()
    
    yield 
    # SHUTDOWN
    print('Application is shutting down.')

def db_create():
    env = os.environ.copy()
    env['PGPASSWORD'] = os.getenv('DB_PASSWORD')
    subprocess.run(
        [
            'psql',
            '-U', 'postgres',
            '-d', 'bank_api',
            '-f', r'D:\vscode\python\Lec_4_API\src\lec_4_api\db\schema.sql',
        ],
        env=env,
        check=True,
    )

def db_set_test():
    env = os.environ.copy()
    env['PGPASSWORD'] = os.getenv('DB_PASSWORD')
    subprocess.run(
        [
            'psql',
            '-U', 'postgres',
            '-d', 'bank_api',
            '-f', r'D:\vscode\python\Lec_4_API\src\lec_4_api\db\seed.sql',
        ],
        env=env,
        check=True,
    )

bank_app = FastAPI(lifespan=my_startup)
config = load_config()
pool = create_pool(config)

user_repo = UserRepository()
user_service = UserServices(user_repo)

account_repo = AccountRepository()
account_service = AccountServices(account_repo)





#BEFORE ROUTER SET APP is here INSTEAD OF ROUTES.PY
ALLOWED_TABLES = {"users", "accounts"}
@bank_app.get('/{info}')
def get_tables(info = 'users'):
    if info not in ALLOWED_TABLES:
        raise HTTPException(
            status_code=404,
            detail='Table not found.'
        )
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f'''
                SELECT *
                FROM {info}
                '''
            )
            return cur.fetchall()

@bank_app.get('/account/{account_id}/balance')
def get_balance(user_id, account_id):
    try:
        with pool.connection() as conn:
            balance = account_service.get_balance(conn , user_id, account_id)

        return {'balance' : balance}

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@bank_app.get('/users/{user_id}/info')
def get_info(user_id):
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

@bank_app.post('/users/create')
def create_user(user: CreateUser):
    try: 
        with pool.connection() as conn:
            user_service.create_user(conn, user)

         
        return {"message": "User created."}

    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))

class CreateAccount(BaseModel):
    user_id: int
    account_name: Literal['Personal', 'Business','Savings']
    currency: Literal['JPY', 'EUR','USD', 'GBP']

@bank_app.post('/accounts/create')
def create_account(account: CreateAccount):
    try: 
        with pool.connection() as conn:
            account_service.create_account(conn, account)
        
        return {"message": "Account created."}

    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))

class Deposit(BaseModel):
    user_id: int
    account_id: int
    amount_to_deposit: Decimal = Field(gt=0)

@bank_app.post('/accounts/deposit')
def deposit_balance(deposit: Deposit):
    try: 
        with pool.connection() as conn:
            account_service.deposit_balance(conn, deposit)   
        return {'message": "Deposit successful'}

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except AccountNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))

class Withdraw(BaseModel):
    user_id: int
    account_id: int
    amount_to_withdraw: Decimal = Field(gt=0)

@bank_app.post('/accounts/withdraw')
def withdraw_balance(withdraw: Withdraw):
    try: 
        with pool.connection() as conn:
            account_service.withdraw_balance(conn, withdraw)   
        return {'message": "Withdraw successful'}

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except WithdrawFail as e:
        raise HTTPException(status_code=404, detail=str(e))


class TransferAmount(BaseModel):
    acc_from: int
    acc_to: int
    transfer_amount: Decimal

@bank_app.post('/accounts/transfer')
def transfer_amount(transfer: TransferAmount):
    try:
        with pool.connection() as conn:
            account_service.transfer_from_to(conn, transfer)
        return {'message' : 'Transfer successful.'}

    except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        
