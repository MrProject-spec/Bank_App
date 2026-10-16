from psycopg_pool import ConnectionPool
from pathlib import Path
import subprocess
import os

DB_DIR = Path(__file__).parent  
TEST_DB = 'bank_api_test'
REAL_DB = 'bank_api'

def create_pool(config):
    db_config = {
        'host': config['host'],
        'port': config['port'],
        'dbname': config['dbname'],
        'user': config['user'],
        'password': config['password'],
    }
    return ConnectionPool(kwargs=db_config,open=True)

def _run_sql_file(dbname: str, filename: str) -> None:
    password = os.getenv('DB_PASSWORD')
    if not password:
        raise RuntimeError('DB_PASSWORD is not set (check your .env or environment).')
    env = os.environ.copy()
    env['PGPASSWORD'] = password
    subprocess.run(
        [
            'psql',
            '-U', 'postgres',
            '-d', dbname,
            '-v', 'ON_ERROR_STOP=1',
            '-f', str(DB_DIR / filename),
        ],
        env=env,
        check=True,
    )

def db_create_test():
    _run_sql_file(TEST_DB, 'schema.sql')

def db_create():
    _run_sql_file(REAL_DB, 'schema.sql')

def db_set_test():
    _run_sql_file(TEST_DB, 'seed.sql')

