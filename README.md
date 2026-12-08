
# Bank App
A banking web app with a FastAPI backend, PostgreSQL database, Redis cache (rate limiting) and an nginx-served frontend, all running in Docker.
For more information about the project, visit https://www.xbennar.com/#projects. [live demo for dashboard: https://bankapi.xbennar.com/]

## Tech stack
- **Backend:** Python, FastAPI, Alembic (migrations), Uvicorn, Redis, SlowApi
- **Database:** PostgreSQL 18
- **Frontend:** nginx (unprivileged)
- **Tooling:** Docker Compose, pytest, ruff, pyright, GitHub Actions, SonarQube


## Getting started
Requirements:
- Docker + Docker Compose


## Run locally
### 1. Clone the repo
```bash
git clone https://github.com/MrProject-spec/Bank_App
cd Bank_App
```

Cloned project structure
```
Bank_App/
├── backend/            # FastAPI app, Alembic migrations, tests
├── frontend/           # Frontend + nginx config
├── docker-compose.yml
├── .env.example
└── README.md
└── Some other stuff, not important
```

### 2. Create the `.env` file
```bash
cp .env.example .env
docker compose up --build
```


### 3. Start the app
```bash
docker compose up --build
```

This builds the images, starts PostgreSQL and Redis, runs the database migrations (via Alembic), and then starts the backend and frontend.

Once it's running, open **http://localhost:8080**.
The frontend is accessible on port 8080, while the backend API, served by Uvicorn, is accessible on port 8000.
In a production environment, port 8000 should not be exposed publicly. Only port 8080 should be accessible from outside the application.

To stop it, press `Ctrl+C`, or run `docker compose down`.



## Services

| Service            | What it does                                                                         |
|-----------------------------------------------------------------------------------------------------------|
| `frontend_service` | nginx serving the frontend on port 8080 and forwarding API requests to the backend   |
| `backend_service`  | FastAPI app (Uvicorn, port 8000 inside the network)                                  |
| `migrate_service`  | Runs `alembic upgrade head` once, before the backend starts                          |
| `db_service`       | PostgreSQL                                                                           |
| `redis_service`    | Redis                                                                                |
| `tests_service`    | pytest with coverage (dev profile)                                                   |
| `pyright_service`  | Static type checking (dev profile)                                                   |


## CI/CD
GitHub Actions workflows are in `.github/workflows/`.


