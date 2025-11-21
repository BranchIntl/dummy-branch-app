set -e

# If DATABASE_URL is not set, construct it from DB_* variables
if [ -z "${DATABASE_URL:-}" ]; then
  DB_USER="${DB_USER:-postgres}"
  DB_PASS="${DB_PASSWORD:-postgres}"
  DB_NAME="${DB_NAME:-microloans}"
  DB_HOST="${DB_HOST:-db}"
  DB_PORT="${DB_PORT:-5432}"
  export DATABASE_URL="postgresql+psycopg2://${DB_USER}:${DB_PASS}@${DB_HOST}:${DB_PORT}/${DB_NAME}"
fi

# Wait for DB (60 seconds)
./scripts/wait-for-db.sh 60 || { echo "Migration wait timed out"; }

if [ -f "alembic.ini" ]; then
  echo "Running alembic upgrade head"
  alembic upgrade head || echo "Alembic failed (continuing startup)"
else
  echo "No alembic.ini found; skipping migrations"
fi
