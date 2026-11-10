from unittest.mock import MagicMock, patch

import pytest
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from bank_api.core.error_handler import InvalidCredentials, UserNotFound
from bank_api.services.user_services import UserServices


def test_get_info_valid():
    user_repo = MagicMock()
    session = MagicMock()
    user_repo.get_user_info.return_value = {
        "user_id": "1",
        "name": "John",
        "email": "text@example.com",
        "role": "user",
    }
    user_service = UserServices(user_repo)
    assert user_service.get_info(session, 1) == {
        "user_id": "1",
        "name": "John",
        "email": "text@example.com",
        "role": "user",
    }


def test_get_info_value_error():
    user_repo = MagicMock()
    session = MagicMock()
    user_service = UserServices(user_repo)
    user_repo.get_user_info.return_value = None
    with pytest.raises(UserNotFound, match="User not found."):
        user_service.get_info(session, 1)


def test_create_user_wrong_passw():
    user_repo = MagicMock()
    session = MagicMock()
    user_service = UserServices(user_repo)
    user_repo.create_user.side_effect = InvalidCredentials(
        "Password does not meet the requirements."
    )
    with pytest.raises(
        InvalidCredentials, match="Password does not meet the requirements."
    ):
        user_service.create_user(session, "josh", "x@test.com", "as3d2ad3qwe")


def test_login_invalid_email():
    user_repo = MagicMock()
    session = MagicMock()
    user_service = UserServices(user_repo)
    user_repo.get_login.return_value = None
    with pytest.raises(InvalidCredentials, match="Invalid email or password."):
        user_service.login_auth(session, "Jx@test.com", "ads2aw13")


def test_login_new_hash():
    user_repo = MagicMock()
    session = MagicMock()
    user_service = UserServices(user_repo)
    user_repo.get_login.return_value = {
        "user_id": 1,
        "email": "Jx@test.com",
        "password": "old_hash",
    }
    with (
        patch.object(PasswordHasher, "verify"),
        patch.object(PasswordHasher, "check_needs_rehash", return_value=True),
        patch.object(PasswordHasher, "hash", return_value="new_hash"),
    ):
        result = user_service.login_auth(session, "Jx@test.com", "ads2aw13")
    assert result == user_repo.get_login.return_value


def test_login_invalid_verify():
    user_repo = MagicMock()
    session = MagicMock()
    user_service = UserServices(user_repo)
    user_repo.get_login.return_value = {
        "password": "some_hashed_password",
        "user_id": 1,
    }

    with (
        patch.object(PasswordHasher, "verify", side_effect=VerifyMismatchError),
        pytest.raises(InvalidCredentials, match="Invalid email or password."),
    ):
        user_service.login_auth(session, "josh@test.com", "wrong_password")


def test_get_role_valid():
    user_repo = MagicMock()
    session = MagicMock()
    user_service = UserServices(user_repo)
    user_repo.get_role.return_value = {"role": "user"}
    r = user_service.get_role(session, 1)
    assert r == "user"


def test_get_role_no_user():
    user_repo = MagicMock()
    session = MagicMock()
    user_service = UserServices(user_repo)
    user_repo.get_role.return_value = None
    with pytest.raises(UserNotFound, match="User not found."):
        user_service.get_role(session, 2)


def test_deact_valid():
    user_repo = MagicMock()
    session = MagicMock()
    user_service = UserServices(user_repo)
    user_repo.soft_delete_user.return_value = True
    user_service.soft_delete_user(session, 1)
    user_repo.soft_delete_user.assert_called_once_with(session, 1)


def test_deact_value_error():
    user_repo = MagicMock()
    session = MagicMock()
    user_service = UserServices(user_repo)
    user_repo.soft_delete_user.return_value = None
    with pytest.raises(UserNotFound, match="User to deactivate not found."):
        user_service.soft_delete_user(session, 1)
