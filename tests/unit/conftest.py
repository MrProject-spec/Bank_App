import pytest
from lec_4_api.main import bank_app

@pytest.fixture(autouse=True)
def reset_limiter():
    bank_app.state.limiter.reset()
    yield
    bank_app.state.limiter.reset()
