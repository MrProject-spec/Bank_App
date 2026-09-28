import psycopg
from .config import load_config 


config = load_config()



def test():
    print(config['host'])

