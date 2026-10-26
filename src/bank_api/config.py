import os 
from dotenv import load_dotenv


load_dotenv()

def load_config():
    return {
        "host": os.getenv("DB_HOST"),
        "port": os.getenv("DB_PORT"),
        "dbname": os.getenv("DB_NAME"),
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD"),
        "JWT_SECRET_KEY" : os.environ["JWT_SECRET_KEY"],
    }

def load_redis_config():
    redis_host = os.getenv("REDIS_HOST", "localhost")
    redis_port = os.getenv("REDIS_PORT", "6379")
    redis_url = os.getenv("REDIS_URL" ,f"redis://{redis_host}:{redis_port}/0")
    return {
        "redis_host": redis_host,
        "redis_port": redis_port,
        "redis_url": redis_url,
        }