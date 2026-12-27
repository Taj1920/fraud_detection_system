FROM python:3.12-slim

WORKDIR /app

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Copy dependency definitions
COPY pyproject.toml uv.lock ./

# Install dependencies without installing the project yet
RUN uv sync --frozen --no-dev --no-install-project

# Copy application code
COPY src/ ./src/ 
COPY backend/ ./backend/
COPY scripts/ ./scripts/

# Install the project
RUN uv sync --frozen --no-dev

# Run the training pipeline
CMD ["uv", "run", "--no-sync", "python", "scripts/train_model.py"]
