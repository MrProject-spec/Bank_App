from bank_api.db.models.accounts import AccountsDB
from bank_api.db.models.users import UsersDb
from bank_api.main import bank_app
from bank_api.repositories.account_repository import AccountRepository
from bank_api.repositories.users_repository import UserRepository

user_repo = UserRepository()
account_repo = AccountRepository()


def get_user_repo():
    return user_repo


def get_account_repo():
    return account_repo


def set_balance(client, amount_to_deposit):
    response = client.post(
        "/api/accounts/deposit",
        params={"account_id": get_account_id(client)},
        json={"amount_to_deposit": amount_to_deposit},
    )
    bank_app.state.limiter.reset()
    assert response.status_code == 200, response.text


def get_account_id(client) -> int:
    response = client.get("/api/account/accounts")
    bank_app.state.limiter.reset()
    assert response.status_code == 200, response.text
    return response.json()[0]["account_id"]


def make_user(conn, hashed_password, name, email) -> int:
    user_repo.create_user(conn, hashed_password, name, email)
    return conn.execute(
        "SELECT user_id FROM users WHERE email = %s", (email,)
    ).fetchone()[0]


def make_account(conn, user_id, currency="EUR") -> int:
    account_repo.create_account(conn, "Personal", currency, user_id)
    return conn.execute(
        "SELECT max(account_id) FROM accounts WHERE user_id = %s", (user_id,)
    ).fetchone()[0]


def make_user_sqla(session, password, name, email, role = "user") -> int:
    user = UsersDb(
        password = password,
        name = name,
        email = email,
        role = role
    )
    session.add(user)
    session.commit()
    return user.user_id

def make_account_sqla(session, user_id, currency="EUR") -> int:
    account = AccountsDB(
        user_id = user_id,
        account_name = "Personal",
        currency = currency,
        )
    session.add(account)
    session.commit()
    return account.account_id