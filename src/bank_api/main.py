from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from redis import Redis
from redis.backoff import NoBackoff
from redis.retry import Retry

from bank_api.api.account_routes import router as account_router
from bank_api.api.debug_routes import router as debug_router
from bank_api.api.error_handler import BankError
from bank_api.api.limiter import setup_limiter
from bank_api.api.user_routes import router as user_router

from .config import load_config, load_redis_config
from .db.database import create_pool, create_sqla_engine, create_sqla_session_factory


def main():
    uvicorn.run("bank_api.main:bank_app", reload=False)


@asynccontextmanager
async def my_startup(app: FastAPI):
    # START UP / when cleaning and reseting db
    config = load_config()
    app.state.pool = create_pool(config)
    app.state.engine = create_sqla_engine(app.state.pool)
    app.state.session_factory = create_sqla_session_factory(app.state.engine)
    redis_config = load_redis_config()
    app.state.redis_client = Redis(
        host=redis_config["redis_host"],
        port=int(redis_config["redis_port"]),
        db=0,
        socket_connect_timeout=2,
        socket_timeout=2,
        retry=Retry(NoBackoff(), 0),
    )
    try:
        yield
    finally:
        # SHUTDOWN
        app.state.pool.close()
        app.state.redis_client.close()
        app.state.engine.dispose()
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
