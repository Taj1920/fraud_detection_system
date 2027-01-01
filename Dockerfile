FROM python:3.12-slim

WORKDIR /app

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Copy dependency definitions
COPY pyproject.toml uv.lock ./

# Install runtime dependencies
RUN uv sync --frozen --no-dev --no-install-project

# Copy application source code
COPY src/ ./src/
COPY backend/ ./backend/
COPY scripts/ ./scripts/

# Copy DVC pipeline configuration
COPY dvc.yaml dvc.lock .dvcignore ./
COPY .dvc/ ./.dvc/

# Install the project
RUN uv sync --frozen --no-dev

# Python configuration
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Default command (overridden by Docker Compose services)
CMD ["uv", "run", "--no-sync", "python", "scripts/train_model.py"]