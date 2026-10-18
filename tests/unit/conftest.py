import os
from pathlib import Path

os.environ["DB_NAME"] = "bank_api_test"

import pytest

import lec_4_api
from lec_4_api.dependencies import pool

SCHEMA = Path(lec_4_api.__file__).parent / 'db' / 'schema.sql'

@pytest.fixture(scope='session', autouse=True) #this will automaticaly run
def only_test_database():
    with pool.connection() as conn:
        name = conn.execute('SELECT current_database()').fetchone()[0]
    assert name.endswith('_test'), f'Refusing to run tests against {name}'

@pytest.fixture(scope='session', autouse=True)
def create_schema(only_test_database):
    with pool.connection() as conn:
        conn.execute(SCHEMA.read_text())   

@pytest.fixture(autouse=True)
def clean_tables(create_schema):
    with pool.connection() as conn:
        conn.execute('TRUNCATE users, accounts, transactions RESTART IDENTITY CASCADE')


