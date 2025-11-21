# Dockerfile (production-ready)
### Stage 1: build wheels ###
FROM python:3.11-slim AS builder
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

# build deps for psycopg2, etc.
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    curl \
  && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
# Build wheels for faster, reproducible installs
RUN python -m pip install --upgrade pip setuptools wheel \
 && pip wheel --no-cache-dir -r requirements.txt -w /wheels

### Stage 2: runtime image ###
FROM python:3.11-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

# Create non-root user
RUN groupadd --system app && useradd --system --gid app --create-home app

# Install only runtime deps needed by system (if any)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    ca-certificates \
    netcat-openbsd \
  && rm -rf /var/lib/apt/lists/*

# Install wheels produced in the builder stage
COPY --from=builder /wheels /wheels
RUN pip install --no-cache-dir /wheels/* \
 && rm -rf /wheels

# Copy application
COPY . .

# Ensure app files are owned by non-root user
RUN chown -R app:app /app

USER app

ENV PORT=8000
EXPOSE 8000

# Healthcheck uses the app's /health endpoint
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s CMD curl -f http://127.0.0.1:8000/health || exit 1

# Run migrations then start gunicorn (scripts/run_gunicorn.sh should be executable)
ENTRYPOINT ["/app/scripts/run_gunicorn.sh"]
