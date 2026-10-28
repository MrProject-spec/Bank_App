from psycopg import Connection
from psycopg.rows import TupleRow
from psycopg_pool import ConnectionPool


def create_pool(config) -> ConnectionPool[Connection[TupleRow]]:
    db_config = {
        "host": config["host"],
        "port": config["port"],
        "dbname": config["dbname"],
        "user": config["user"],
        "password": config["password"],
    }
    return ConnectionPool(
        kwargs=db_config, open=True, check=ConnectionPool.check_connection
    )
