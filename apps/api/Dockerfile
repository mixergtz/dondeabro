FROM python:3.12-slim

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Install all dependencies to the system Python so they survive the volume mount.
# Keep in sync with pyproject.toml. Switch to `uv sync` once uv.lock is committed.
RUN uv pip install --system --no-cache \
    "fastapi[standard]>=0.111.0" \
    "uvicorn[standard]>=0.30.0" \
    "sqlmodel>=0.0.19" \
    "sqlalchemy[asyncio]>=2.0.0" \
    "asyncpg>=0.29.0" \
    "alembic>=1.13.0" \
    "pydantic-settings>=2.3.0" \
    "geoalchemy2>=0.15.0" \
    "psycopg2-binary>=2.9.0" \
    "pytest>=8.2.0" \
    "pytest-asyncio>=0.23.0" \
    "httpx>=0.27.0" \
    "ruff>=0.5.0"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
