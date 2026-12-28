# 1. Start from a minimal official Linux Python 3.12 image
FROM python:3.12-slim

# 2. Copy the compiled uv binary directly from Astral's official image
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# 3. Set the working directory inside the container
WORKDIR /app

# 4. Copy ONLY dependency manifests first (for Docker layer caching)
COPY pyproject.toml uv.lock ./

# 5. Install exact locked production dependencies (no dev tools like httpx)
RUN uv sync --frozen --no-dev --no-cache

# 6. Now copy your application code
COPY api.py ./

# 7. Put the container's .venv binaries on PATH
ENV PATH="/app/.venv/bin:$PATH"

# 8. Document the port FastAPI will listen on
EXPOSE 8000

# 9. Run FastAPI in production mode (no --reload) bound to all interfaces
CMD ["fastapi", "run", "api.py", "--host", "0.0.0.0", "--port", "8000"]