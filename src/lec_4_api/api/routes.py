from fastapi import FastAPI
from ..main import app




@app.get('/account/{account_id}/balance')
def get_balance(account_id):
    ...
