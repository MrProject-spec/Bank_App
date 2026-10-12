from psycopg_pool import ConnectionPool
import subprocess
import os


def create_pool(config):
    db_config = {
        'host': config['host'],
        'port': config['port'],
        'dbname': config['dbname'],
        'user': config['user'],
        'password': config['password'],
    }
    return ConnectionPool(kwargs=db_config,open=True)


def db_create():
    env = os.environ.copy()
    env['PGPASSWORD'] = os.getenv('DB_PASSWORD')
    subprocess.run(
        [
            'psql',
            '-U', 'postgres',
            '-d', 'bank_api',
            '-f', r'D:\vscode\python\Lec_4_API\src\lec_4_api\db\schema.sql',
        ],
        env=env,
        check=True,
    )
def db_set_test():
    env = os.environ.copy()
    env['PGPASSWORD'] = os.getenv('DB_PASSWORD')
    subprocess.run(
        [
            'psql',
            '-U', 'postgres',
            '-d', 'bank_api',
            '-f', r'D:\vscode\python\Lec_4_API\src\lec_4_api\db\seed.sql',
        ],
        env=env,
        check=True,
    )

