import pytest
from fastapi.testclient import TestClient

from bank_api.main import bank_app
from bank_api.api.user_routes import CreateUser
from bank_api.dependencies import get_pool,user_service



