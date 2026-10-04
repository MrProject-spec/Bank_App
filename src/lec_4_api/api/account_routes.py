from fastapi import APIRouter, HTTPException, Depends
from ..repositories.account_repository import AccountNotFound, WithdrawFail

from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, Field
from ..dependencies import get_pool, get_account_service

router = APIRouter()

@router.get('/api/account/{account_id}/balance')
def get_balance(user_id, account_id, pool=Depends(get_pool), account_service=Depends(get_account_service)):
    try:
        with pool.connection() as conn:
            balance = account_service.get_balance(conn , user_id, account_id)

        return {'balance' : balance}

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

class CreateAccount(BaseModel):
    user_id: int
    account_name: Literal['Personal', 'Business','Savings']
    currency: Literal['JPY', 'EUR','USD', 'GBP']


@router.post('/api/accounts/create')
def create_account(account: CreateAccount, pool=Depends(get_pool), account_service=Depends(get_account_service)):
    try: 
        with pool.connection() as conn:
            account_service.create_account(conn, account)
        
        return {"message": "Account created."}

    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


class Deposit(BaseModel):
    user_id: int
    amount_to_deposit: Decimal = Field(gt=0)

@router.post('/api/accounts/{account_id}/deposit')
def deposit_balance(account_id: int, deposit: Deposit, pool=Depends(get_pool), account_service=Depends(get_account_service)):
    try: 
        with pool.connection() as conn:
            account_service.deposit_balance(conn, account_id, deposit)   
        return {'message": "Deposit successful'}

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except AccountNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))

class Withdraw(BaseModel):
    user_id: int
    amount_to_withdraw: Decimal = Field(gt=0)

@router.post('/api/accounts/{account_id}/withdraw')
def withdraw_balance(account_id: int, withdraw: Withdraw, pool=Depends(get_pool), account_service=Depends(get_account_service)):
    try: 
        with pool.connection() as conn:
            account_service.withdraw_balance(conn, account_id, withdraw)   
        return {'message": "Withdraw successful'}

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except WithdrawFail as e:
        raise HTTPException(status_code=404, detail=str(e))


class TransferAmount(BaseModel):
    acc_from: int
    acc_to: int
    transfer_amount: Decimal

@router.post('/api/accounts/transfer')
def transfer_amount(transfer: TransferAmount, pool=Depends(get_pool), account_service=Depends(get_account_service)):
    try:
        with pool.connection() as conn:
            account_service.transfer_from_to(conn, transfer)
        return {'message' : 'Transfer successful.'}

    except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        
