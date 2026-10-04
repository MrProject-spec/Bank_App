from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
import subprocess
import os


from .api.account_routes import router as account_router
from .api.user_routes import router as user_router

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
bank_app.include_router(account_router)
bank_app.include_router(user_router)









