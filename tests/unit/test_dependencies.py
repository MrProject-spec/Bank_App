import pytest
from unittest.mock import MagicMock

from bank_api.repositories.account_repository import AccountRepository
from bank_api.services.account_services import AccountServices
from bank_api.dependencies import get_account_service


def test_account_service():
    service = get_account_service()
    assert isinstance(service, AccountServices)

