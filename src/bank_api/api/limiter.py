import os

from fastapi import FastAPI
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address


from ..config import load_redis_config


# sets up for local limiter tests
if os.getenv("USE_REDIS", "true").lower() == "true":
    _storage_uri = load_redis_config()["redis_url"]
else:
    _storage_uri = "memory://"



limiter = Limiter(
    key_func=get_remote_address, storage_uri=_storage_uri
)

# second limiter for health
local_limiter = Limiter(
    key_func=get_remote_address, storage_uri="memory://"
)


def setup_limiter(bank_app: FastAPI) -> None:
    bank_app.state.limiter = limiter
    bank_app.add_exception_handler(
        RateLimitExceeded,
        _rate_limit_exceeded_handler,  # type: ignore[arg-type]
    )
