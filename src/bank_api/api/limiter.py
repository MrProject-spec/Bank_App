import os
from fastapi import FastAPI
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

redis_host = os.getenv("REDIS_HOST")
redis_port = os.getenv("REDIS_PORT")
redis_url = f"redis://{redis_host}:{redis_port}/0"

limiter = Limiter(key_func=get_remote_address, storage_uri=redis_url)

def setup_limiter(bank_app: FastAPI) -> None:
    bank_app.state.limiter = limiter
    bank_app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

