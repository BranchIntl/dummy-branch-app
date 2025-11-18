# Stage 1: builder (optional if you have compiled assets)
FROM python:3.11-slim AS builder
WORKDIR /app
ENV PIP_NO_CACHE_DIR=1
COPY requirements.txt .
RUN pip install --upgrade pip && pip wheel --wheel-dir /wheels -r requirements.txt

# Stage 2: runtime
FROM python:3.11-slim
WORKDIR /app
# system deps if required
RUN apt-get update && apt-get install -y --no-install-recommends gcc libpq-dev && rm -rf /var/lib/apt/lists/*

# copy wheels and install
COPY --from=builder /wheels /wheels
COPY requirements.txt .
RUN pip install --no-cache /wheels/*

# Copy app
COPY . /app

ENV PYTHONUNBUFFERED=1
ENV FLASK_ENV=production
ENV PORT=8000
EXPOSE 8000

# Add non-root user for safety
RUN useradd --create-home --uid 1000 appuser
USER appuser

# Run migrations are done manually via docker-compose exec when needed
# Start the app with gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "wsgi:app", "--workers", "3", "--worker-class", "gthread", "--threads", "2", "--log-level", "info"]

# Healthcheck
HEALTHCHECK --interval=30s --timeout=5s --retries=3 CMD curl -f http://localhost:8000/health || exit 1
