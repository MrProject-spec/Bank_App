from .db.database import create_pool
from .config import load_config
from fastapi import FastAPI



config = load_config()
pool = create_pool(config)

app = FastAPI()





