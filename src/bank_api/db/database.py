from psycopg import Connection
from psycopg.rows import TupleRow
from psycopg_pool import ConnectionPool
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool


def create_pool(config) -> ConnectionPool[Connection[TupleRow]]:
    db_config = {
        "host": config["host"],
        "port": config["port"],
        "dbname": config["dbname"],
        "user": config["user"],
        "password": config["password"],
    }
    return ConnectionPool(
        kwargs=db_config, open=True, check=ConnectionPool.check_connection, close_returns=True, timeout=2, 
    )


def create_sqla_engine(pool) -> Engine:
    return create_engine(
        url="postgresql+psycopg://", # rest is not need as pool.getconn carry info about db config
        poolclass=NullPool,
        creator=pool.getconn(timeout=2),
    )

def create_sqla_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(
        bind=engine, autoflush=False, expire_on_commit=False
    )
