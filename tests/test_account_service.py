import pytest  
from decimal import Decimal
from unittest.mock import MagicMock

from lec_4_api.services.account_services import AccountServices



def test_get_balance_return_row():
    account_repo = MagicMock()
    account_repo.get_balance_for_user.return_value = {'balance': Decimal('50.00')}  
    service = AccountServices(account_repo)
    result = service.get_balance(None, 1, 1)
    assert result == Decimal('50.00')

def test_get_balance_value_error():
    account_repo = MagicMock()
    account_repo.get_balance_for_user.return_value = None
    service = AccountServices(account_repo)
    with pytest.raises(ValueError, match='Account not found.'):
        service.get_balance(None, 1, 20)


