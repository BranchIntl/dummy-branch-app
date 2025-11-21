set -e
HOST="${DB_HOST:-}"
PORT="${DB_PORT:-}"

if [ -z "$HOST" ] && [ -n "$DATABASE_URL" ]; then
  # extract host (supports formats like user:pass@host:port/db or postgresql+psycopg2://...)
  HOST=$(echo "$DATABASE_URL" | sed -E 's#.*@([^:/]+).*#\1#')
fi

HOST=${HOST:-db}
PORT=${PORT:-5432}

MAX=${1:-60}
n=0
until nc -z "$HOST" "$PORT"; do
  n=$((n+1))
  if [ "$n" -ge "$MAX" ]; then
    echo "DB timeout"
    exit 1
  fi
  echo "Waiting ${HOST}:${PORT} (${n}/${MAX})..."
  sleep 1
done
echo "Database ${HOST}:${PORT} is available"
