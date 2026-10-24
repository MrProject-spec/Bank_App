# syntax=docker/dockerfile:1

# Use the dev image to build and install dependencies.
FROM dhi.io/python:3.13-dev AS builder

# Add uv
COPY --from=ghcr.io/astral-sh/uv:0.8.15 /uv /uvx /bin/

WORKDIR /bank_api

# Configure uv to use the virtual environment
ENV UV_PROJECT_ENVIRONMENT=/venv
ENV PYTHONPATH=/bank_api/src
# Copy dependency definitions first for better Docker caching
COPY pyproject.toml uv.lock ./

# Install dependencies without installing the project itself yet
RUN uv sync --frozen --no-install-project

# Copy application source directly from your computer
COPY . .

# Expose the port that the application listens on.
EXPOSE 8000

# Run the application.
CMD ["/venv/bin/python3", "-m", "uvicorn", "bank_api.main:bank_app", "--host=0.0.0.0", "--port=8000"]

# Prod build stage: same steps, but without dev tools
FROM dhi.io/python:3.13-dev AS prod-build
COPY --from=ghcr.io/astral-sh/uv:0.8.15 /uv /uvx /bin/
WORKDIR /bank_api
ENV UV_PROJECT_ENVIRONMENT=/venv
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project --no-dev
COPY . .

# Final stage: minimal runtime image
FROM dhi.io/python:3.13 AS production
WORKDIR /bank_api
ENV PYTHONPATH=/bank_api/src
COPY --from=prod-build /venv /venv
COPY --from=prod-build /bank_api /bank_api
EXPOSE 8000
CMD ["/venv/bin/python3", "-m", "uvicorn", "bank_api.main:bank_app", "--host=0.0.0.0", "--port=8000"]