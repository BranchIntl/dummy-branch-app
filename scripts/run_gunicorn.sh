if [ ! -f scripts/run_gunicorn.sh ]; then
  cat > scripts/run_gunicorn.sh <<'EOF'
#!/usr/bin/env bash
set -e

if [ -x "./scripts/migrate.sh" ]; then
  echo "Running migrations..."
  ./scripts/migrate.sh || echo "Migration failed — continuing"
fi

exec gunicorn "wsgi:app" --bind "0.0.0.0:${PORT:-8000}" --workers 2 --timeout 30 --access-logfile '-' --error-logfile '-'
EOF
fi
