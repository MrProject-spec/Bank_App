from .db.database import create_pool
from .config import load_config
from .repositories.account_repository import AccountRepository
from .services.account_services import AccountServices


from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
import subprocess
import os

# When testing, have both db create and db set
@asynccontextmanager
async def my_startup(app: FastAPI):
    # START UP
    db_create()
    db_set_test()
    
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

app = FastAPI(lifespan=my_startup)
config = load_config()
pool = create_pool(config)

account_repo = AccountRepository()
account_service = AccountServices(account_repo)



#BEFORE ROUTER SET HER INSTEAD OF ROUTES.PY
@app.get('/account/{account_id}/balance')
def get_balance(user_id, account_id):
    try:
        with pool.connection() as conn:
            balance = account_service.get_balance(conn , user_id, account_id)

        return {'balance' : balance}

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))