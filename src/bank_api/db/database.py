from psycopg_pool import ConnectionPool
from pathlib import Path
import subprocess
import os

DB_DIR = Path(__file__).parent  
TEST_DB = "bank_api_test"
REAL_DB = "bank_api"

def create_pool(config):
    db_config = {
        "host": config["host"],
        "port": config["port"],
        "dbname": config["dbname"],
        "user": config["user"],
        "password": config["password"],
    }
    return ConnectionPool(kwargs=db_config,open=True)

