from psycopg import Connection
from psycopg.rows import TupleRow
from psycopg_pool import ConnectionPool
from sqlalchemy import Engine, create_engine, URL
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


def create_sqla_engine(config) -> Engine:
    url = URL.create(   
        drivername="postgresql+psycopg",
        username=config["user"],
        password=config["password"],
        host=config["host"],
        port=int(config["port"]),
        database=config["dbname"],
    )
    return create_engine(
        url,
        pool_size=3,
        max_overflow=2,
        pool_timeout=2,
        pool_pre_ping=True,
    )

def create_sqla_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(
        bind=engine, autoflush=False, expire_on_commit=False
    )
