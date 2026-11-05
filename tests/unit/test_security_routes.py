from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from typing import cast
from unittest.mock import MagicMock

import jwt
import pytest
from starlette.requests import Request

from bank_api.core.error_handler import (
    AdminRequired,
    AuthRequired,
    ExpiredSignature,
    InvalidToken,
)
from bank_api.core.security import (
    ALGORITHM,
    SECRET_KEY,
    create_access_token,
    get_auth_role,
    get_token_user_id,
    require_admin,
)


def test_get_token_user_id_valid():
    token = create_access_token(1)
    request = SimpleNamespace(cookies={"jwt_token": token})
    user_service = MagicMock()
    user_service.is_active.return_value = True

    result = get_token_user_id(
        cast(Request, request), session=MagicMock(), user_service=user_service
    )
    assert result == 1
    user_service.is_active.assert_called_once()


def test_auth_required():
    request = SimpleNamespace(cookies={"jwt_token": None})
    with pytest.raises(AuthRequired) as e:
        get_token_user_id(cast(Request, request))
    assert e.value.status_code == 401
    assert e.value.detail == ("Authentication required.")


def test_token_expired():
    expires = datetime.now(UTC) - timedelta(minutes=1)
    expired_token = jwt.encode(
        {"user_id": 1, "exp": expires}, SECRET_KEY, algorithm=ALGORITHM
    )
    request = SimpleNamespace(cookies={"jwt_token": expired_token})
    with pytest.raises(ExpiredSignature) as e:
        get_token_user_id(cast(Request, request))
    assert e.value.status_code == 401
    assert e.value.detail == ("Expired token.")


def test_token_invalid():
    request = SimpleNamespace(cookies={"jwt_token": "123"})
    with pytest.raises(InvalidToken) as e:
        get_token_user_id(cast(Request, request))
    assert e.value.status_code == 401
    assert e.value.detail == ("Invalid token.")


def test_token_without_user_id_returns_401():
    token = create_access_token(None)
    request = SimpleNamespace(cookies={"jwt_token": token})

    with pytest.raises(InvalidToken) as e:
        get_token_user_id(cast(Request, request))
    assert e.value.status_code == 401
    assert e.value.detail == ("Invalid token.")


def test_get_role_returns_role():
    user_service = MagicMock()
    user_service.get_role.return_value = "admin"
    role = get_auth_role(
        authenticated_user_id=7, session=MagicMock(), user_service=user_service
    )
    assert role == "admin"
    assert user_service.get_role.call_args.args[1] == 7


def test_get_role_user_error():
    user_service = MagicMock()
    user_service.get_role.side_effect = InvalidToken("Invalid token.")
    with pytest.raises(InvalidToken) as e:
        get_auth_role(
            authenticated_user_id=7, session=MagicMock(), user_service=user_service
        )
    assert e.value.status_code == 401
    assert e.value.detail == "Invalid token."


def test_require_admin_role(role="user"):
    with pytest.raises(AdminRequired) as e:
        require_admin(role)
    assert e.value.status_code == 403
    assert e.value.detail == "Admin only."
