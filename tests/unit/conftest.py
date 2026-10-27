import os

import pytest

os.environ["REDIS_URL"] = "memory://"
from bank_api.main import bank_app


@pytest.fixture(autouse=True)
def reset_limiter():
    bank_app.state.limiter.reset()
    yield
    bank_app.state.limiter.reset()
