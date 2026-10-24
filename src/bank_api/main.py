from fastapi import FastAPI
from contextlib import asynccontextmanager
import uvicorn

from bank_api.db.database import db_create, db_create_test, db_set_test
from bank_api.api.account_routes import router as account_router
from bank_api.api.user_routes import router as user_router
from bank_api.api.debug_routes import router as debug_router
from bank_api.api.limiter import setup_limiter
from bank_api.dependencies import pool

# i dont want to write sxsdklad before run
def main():
    uvicorn.run("bank_api.main:bank_app", reload=True)

# When testing, have both db create and db set
@asynccontextmanager
async def my_startup(bank_app: FastAPI):
    # START UP / when cleaning and reseting db
    #db_create()
    #db_create_test()
    #db_set_test()
    
    yield 
    # SHUTDOWN
    pool.close()
    print("Application is shutting down.")



bank_app = FastAPI(lifespan=my_startup)

setup_limiter(bank_app)

bank_app.include_router(account_router)
bank_app.include_router(user_router)
bank_app.include_router(debug_router)

if __name__ == "__main__":
    main()




