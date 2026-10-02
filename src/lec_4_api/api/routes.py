from fastapi import FastAPI
from ..main import bank_app, account_service, pool


'''

@app.get('/account/{account_id}/balance')
def get_balance(user_id, account_id):
    with pool.connection() as conn:
        balance = account_service.get_balance(conn , user_id, account_id)

    return {'balance' : balance}

''' 