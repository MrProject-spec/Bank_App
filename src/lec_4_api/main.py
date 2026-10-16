from fastapi import FastAPI
from contextlib import asynccontextmanager

from .db.database import db_create, db_create_test, db_set_test
from .api.account_routes import router as account_router
from .api.user_routes import router as user_router
from .api.debug_routes import router as debug_router

# When testing, have both db create and db set
@asynccontextmanager
async def my_startup(bank_app: FastAPI):
    # START UP / when cleaning and reseting db
    #db_create()
    #db_create_test()
    #db_set_test()
    
    yield 
    # SHUTDOWN
    print('Application is shutting down.')


bank_app = FastAPI(lifespan=my_startup)
bank_app.include_router(account_router)
bank_app.include_router(user_router)
bank_app.include_router(debug_router)








