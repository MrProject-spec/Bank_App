from fastapi import FastAPI
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import uvicorn

from bank_api.api.account_routes import router as account_router
from bank_api.api.user_routes import router as user_router
from bank_api.api.debug_routes import router as debug_router
from bank_api.api.limiter import setup_limiter
from bank_api.dependencies import pool
from bank_api.api.error_handler import BankError

def main():
    uvicorn.run("bank_api.main:bank_app", reload=False)

# When testing, have both db create and db set
@asynccontextmanager
async def my_startup(bank_app: FastAPI):
    # START UP / when cleaning and reseting db
    
    yield 
    # SHUTDOWN
    pool.close()
    print("Application is shutting down.")



bank_app = FastAPI(lifespan=my_startup)

# Handels errors, which are called from api/error_handler
@bank_app.exception_handler(BankError)
def bank_error_handler(request, exc: BankError):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

setup_limiter(bank_app)

bank_app.include_router(account_router)
bank_app.include_router(user_router)
bank_app.include_router(debug_router)

if __name__ == "__main__":
    main()




