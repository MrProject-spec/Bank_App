from fastapi import FastAPI
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from ..config import load_redis_config

limiter = Limiter(
    key_func=get_remote_address, storage_uri=load_redis_config()["redis_url"]
)

local_limiter = Limiter(
    key_func=get_remote_address, storage_uri="memory://"
)


def setup_limiter(bank_app: FastAPI) -> None:
    bank_app.state.limiter = limiter
    bank_app.add_exception_handler(
        RateLimitExceeded,
        _rate_limit_exceeded_handler,  # type: ignore[arg-type]
    )
