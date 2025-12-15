# Flask Microloans API + Postgres (Docker)

Minimal REST API for microloans, built with Flask, SQLAlchemy, Alembic, and PostgreSQL (via Docker Compose).

## Quick start

### HTTPS local domain (`https://branchloans.com`)

#### 1) Map the domain to localhost

**Windows:**

Edit this file as Administrator:

`C:\Windows\System32\drivers\etc\hosts`

Add this line:

```
127.0.0.1 branchloans.com
```

**macOS:**

```bash
sudo sh -c 'echo "127.0.0.1 branchloans.com" >> /etc/hosts'
```

**Linux:**

```bash
sudo sh -c 'echo "127.0.0.1 branchloans.com" >> /etc/hosts'
```

#### 2) Generate a self-signed TLS cert (stored in `certs/`)

**Windows (PowerShell):**

You need `openssl` available in your `PATH`.

```powershell
Set-ExecutionPolicy -Scope Process Bypass
./scripts/generate-dev-cert.ps1
```

If you don’t have OpenSSL available in PowerShell, you can run the bash script from WSL:

```bash
chmod +x scripts/generate-dev-cert.sh
./scripts/generate-dev-cert.sh
```

**macOS (bash):**

```bash
chmod +x scripts/generate-dev-cert.sh
./scripts/generate-dev-cert.sh
```

**Linux (bash):**

```bash
chmod +x scripts/generate-dev-cert.sh
./scripts/generate-dev-cert.sh
```

Note: This is a self-signed certificate; your browser will warn you.

```bash
# 1) Start an environment (pick one): dev | staging | prod
#    (dev has hot reload + debug; staging mimics prod; prod uses JSON access logs + persistent DB volume)
docker compose --env-file .env.dev --profile dev up -d --build

# 2) Run DB migrations
docker compose exec api-dev alembic upgrade head

# 3) Seed dummy data (idempotent)
docker compose exec api-dev python scripts/seed.py

# 4) Hit endpoints
curl -k https://branchloans.com/health
curl -k https://branchloans.com/api/loans
```

Note: In Windows PowerShell, `curl` may be an alias for `Invoke-WebRequest`. Use `curl.exe -k https://branchloans.com/health`.

## Configuration

See `.env.example` for supported variables.

### Switching environments

```bash
# Development
docker compose --env-file .env.dev --profile dev up -d --build

# Staging
docker compose down --remove-orphans
docker compose --env-file .env.staging --profile staging up -d --build

# Production (local simulation)
docker compose down --remove-orphans
docker compose --env-file .env.prod --profile prod up -d --build
```

### Environment differences

- `dev`: hot reload via bind mount + Flask `--debug`; DB exposed on host port `DB_PORT_DEV`.
- `staging`: gunicorn, medium-ish container limits.
- `prod`: gunicorn with JSON access logs (`gunicorn.conf.py`), larger limits, DB persisted in `db_data_prod` volume.

## API

- GET `/health` → `{ "status": "ok" }`
- GET `/api/loans` → list all loans
- GET `/api/loans/:id` → get loan by id
- POST `/api/loans` → create loan (status defaults to `pending`)

Example create:
```bash
curl -k -X POST https://branchloans.com/api/loans \
  -H 'Content-Type: application/json' \
  -d '{
    "borrower_id": "usr_india_999",
    "amount": 12000.50,
    "currency": "INR",
    "term_months": 6,
    "interest_rate_apr": 24.0
  }'
```

- GET `/api/stats` → aggregate stats: totals, avg, grouped by status/currency.

## Development

- App entrypoint: `wsgi.py` (`wsgi:app`)
- Flask app factory: `app/__init__.py`
- Models: `app/models.py`
- Migrations: `alembic/`

## Notes

- Amounts are validated server-side (0 < amount ≤ 50000).
- No authentication for this prototype.

## CI/CD (GitHub Actions)

Workflow: `.github/workflows/ci.yml`

- On pull requests: runs tests, builds the Docker image, and runs a Trivy vulnerability scan (fails on `CRITICAL`).
- On `main` pushes: runs the same stages and then pushes the image to GitHub Container Registry (GHCR).

Security checks:
- `hadolint` validates `Dockerfile` best practices.
- Trivy scans both OS and Python library vulnerabilities and produces a CycloneDX SBOM artifact.

Image tags:
- `ghcr.io/<owner>/<repo>:<git-sha>`
- `ghcr.io/<owner>/<repo>:latest` (main only)

Secrets:
- Uses the built-in `GITHUB_TOKEN` to authenticate to GHCR (no registry password committed to the repo).

## Security hardening

- API image uses a multi-stage build and runs as a non-root user.
- Build context is restricted via `.dockerignore` (e.g., avoids copying `certs/`, tests, and git metadata into the image).
- Nginx runs as an unprivileged container (host `443` maps to container `8443`).
- Staging/prod containers drop Linux capabilities, enable `no-new-privileges`, and use a read-only root filesystem with `tmpfs` for writable paths.

## Troubleshooting

```bash
# Container status + health
docker compose ps

# Logs
docker compose logs -f nginx-dev
docker compose logs -f api-dev

# If switching profiles, clean orphans
docker compose down --remove-orphans

# Verify HTTPS locally
curl -k https://branchloans.com/health
```