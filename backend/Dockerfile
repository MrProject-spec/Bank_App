# syntax=docker/dockerfile:1
# use the latest stable 1.x version of the Dockerfile syntax.


# Use the dev image to build and install dependencies.
FROM dhi.io/python:3.13-dev AS builder

# Add uv
COPY --from=ghcr.io/astral-sh/uv:0.8.15 /uv /uvx /bin/

WORKDIR /backend_bank_app

# Configure uv to use the virtual environment
ENV UV_PROJECT_ENVIRONMENT=/venv
ENV PYTHONPATH=/backend_bank_app/src
ENV PATH="/venv/bin:$PATH"
# Copy dependency definitions first for better Docker caching
COPY pyproject.toml uv.lock ./

# Install dependencies without installing the project itself yet
RUN uv sync --frozen --no-install-project --no-build

# Copy application source directly from your computer
COPY . .

# Windows files can show up as executable in the container, which triggers ruff EXE002, so we need to remove bits which are set when copying
RUN find . -name "*.py" -exec chmod -x {} +

# Expose the port that the application listens on.
EXPOSE 8000

# Run the application.
# Making ASGI server for connecting FastAPI, default CMD
CMD ["/venv/bin/python3", "-m", "uvicorn", "bank_api.main:bank_app", "--host=0.0.0.0", "--port=8000"]

# Prod build stage: same steps, but without dev tools
FROM dhi.io/python:3.13-dev AS prod-build
COPY --from=ghcr.io/astral-sh/uv:0.8.15 /uv /uvx /bin/
WORKDIR /backend_bank_app
ENV UV_PROJECT_ENVIRONMENT=/venv
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project --no-dev --no-build
COPY src ./src
COPY migrations ./migrations
COPY alembic.ini ./alembic.ini

# Final stage: minimal runtime image
FROM dhi.io/python:3.13 AS production
WORKDIR /backend_bank_app
ENV PYTHONPATH=/backend_bank_app/src
COPY --from=prod-build /venv /venv
COPY --from=prod-build /backend_bank_app /backend_bank_app
EXPOSE 8000
# Making ASGI server for connecting FastAPI, default CMD
CMD ["/venv/bin/python3", "-m", "uvicorn", "bank_api.main:bank_app", "--host=0.0.0.0", "--port=8000"]