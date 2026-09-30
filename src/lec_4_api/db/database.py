from psycopg_pool import ConnectionPool

def create_pool(config):
    return ConnectionPool(kwargs=config)


