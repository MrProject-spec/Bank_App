from bank_api.dependencies import get_account_service
from bank_api.services.account_services import AccountServices


def test_account_service():
    service = get_account_service()
    assert isinstance(service, AccountServices)
