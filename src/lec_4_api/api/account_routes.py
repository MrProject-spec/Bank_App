from fastapi import APIRouter, HTTPException, Depends, Body
from ..repositories.account_repository import AccountNotFound, WithdrawFail
from ..core.security import get_token_user_id



from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, Field
from ..dependencies import get_pool, get_account_service

router = APIRouter()

@router.get('/api/account/balance')
def get_balance(
    account_id: int,
    authenticated_user_id: int=Depends(get_token_user_id),
    pool=Depends(get_pool), 
    account_service=Depends(get_account_service)
    ):
    
    try:
        with pool.connection() as conn:
            balance = account_service.get_balance(conn , account_id, authenticated_user_id)

        return {'balance' : balance}

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get('/api/account/accounts')
def get_accounts(
    authenticated_user_id: int=Depends(get_token_user_id),
    pool=Depends(get_pool),
    account_service=Depends(get_account_service)
    ):

    try:
        with pool.connection() as conn:
            accounts = account_service.get_accounts(conn ,authenticated_user_id)

        return accounts

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

class CreateAccount(BaseModel):
    account_name: Literal['Personal', 'Business','Savings']
    currency: Literal['JPY', 'EUR','USD', 'GBP']


@router.post('/api/accounts/create')
def create_account(
    account: CreateAccount, 
    authenticated_user_id: int = Depends(get_token_user_id), 
    pool=Depends(get_pool), 
    account_service=Depends(get_account_service)
    ):
    try: 
        with pool.connection() as conn:
            account_service.create_account(conn, account, authenticated_user_id)
        
        return {'message': 'Account created.'}

    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.post('/api/accounts/deposit')
def deposit_balance(
    account_id: int, 
    amount_to_deposit: Decimal = Body(gt=0, max_digits=19, decimal_places=4, embed=True), 
    authenticated_user_id: int = Depends(get_token_user_id), 
    pool = Depends(get_pool), 
    account_service = Depends(get_account_service)
    ):
    
    try: 
        with pool.connection() as conn:
            account_service.deposit_balance(conn, account_id, amount_to_deposit, authenticated_user_id)   
        return {'message': 'Deposit successful'}

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except AccountNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post('/api/accounts/withdraw')
def withdraw_balance(
    account_id: int, 
    amount_to_withdraw: Decimal = Body(gt=0, max_digits=19, decimal_places=4, embed=True), 
    authenticated_user_id: int = Depends(get_token_user_id), 
    pool=Depends(get_pool), 
    account_service=Depends(get_account_service)
    ):

    try: 
        with pool.connection() as conn:
            account_service.withdraw_balance(conn, account_id, amount_to_withdraw, authenticated_user_id)   
        return {'message': 'Withdraw successful'}

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except WithdrawFail as e:
        raise HTTPException(status_code=404, detail=str(e))


class TransferAmount(BaseModel):
    acc_from: int
    acc_to: int
    transfer_amount: Decimal = Field(gt=0, max_digits=19, decimal_places=4)

@router.post('/api/accounts/transfer')
def transfer_amount(
    transfer: TransferAmount,
    authenticated_user_id: int=Depends(get_token_user_id), 
    pool=Depends(get_pool), 
    account_service=Depends(get_account_service)
    ):

    try:
        with pool.connection() as conn:
            account_service.transfer_from_to(conn, transfer, authenticated_user_id)
        return {'message' : 'Transfer successful.'}

    except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        
