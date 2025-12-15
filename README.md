# Flask Microloans API + Postgres (Docker)

Containerized Flask API backed by PostgreSQL, fronted by Nginx for local HTTPS at `https://branchloans.com`.

## Architecture

```
Browser
	|
	| HTTPS :443 (self-signed)
	v
Nginx (nginx-<env>)
	|
	| HTTP :8000 (Docker network)
	v
Loan API (api-<env>)  --->  Postgres (db-<env>)

Health checks:
- api-<env>: GET http://127.0.0.1:8000/health
- db-<env>:  pg_isready
```

Mermaid diagram (source: `ARCHITECTURE.mmd`):

```mermaid
flowchart LR
	B[Browser] -->|HTTPS :443| N[Nginx nginx-<env>]
	N -->|HTTP :8000| A[Loan API api-<env>]
	A -->|Postgres :5432| D[(PostgreSQL db-<env>)]

	subgraph Docker_Compose[docker compose]
		N
		A
		D
	end

	HC1[[Healthcheck: GET /health]] -.-> A
	HC2[[Healthcheck: pg_isready]] -.-> D
```

## Quick start (local HTTPS)

### 1) Map the local domain

Add `127.0.0.1 branchloans.com` to your hosts file.

- Windows: `C:\Windows\System32\drivers\etc\hosts`
- macOS/Linux: `/etc/hosts`

Verify the machine you will run `curl` from resolves it locally:

```bash
getent hosts branchloans.com || true
```

If you are running containers on a remote VM and testing from your laptop, add the hosts entry on your laptop pointing to the VM IP (not `127.0.0.1`).

### 2) Generate a self-signed cert

This writes:
- `certs/branchloans.com.crt`
- `certs/branchloans.com.key`

PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
./scripts/generate-dev-cert.ps1
```

Bash:

```bash
chmod +x scripts/generate-dev-cert.sh
./scripts/generate-dev-cert.sh
```

Important: the Nginx image runs as a non-root user. Make the cert and key readable by the container:

```bash
chmod 755 certs
chmod 644 certs/branchloans.com.crt
chmod 644 certs/branchloans.com.key
```

### 3) Run (dev)

```bash
docker compose --env-file .env.dev --profile dev up -d --build
docker compose exec api-dev alembic upgrade head
docker compose exec api-dev python scripts/seed.py
curl -k https://branchloans.com/health
curl -k https://branchloans.com/api/loans
```

PowerShell note: use `curl.exe` if `curl` is aliased.

## Multi-environment (single compose file)

Environments are implemented using Compose profiles and `.env.<env>` files.

### Switch environments

```bash
docker compose down --remove-orphans

docker compose --env-file .env.dev --profile dev up -d --build
docker compose --env-file .env.staging --profile staging up -d --build
docker compose --env-file .env.prod --profile prod up -d --build
```

### What differs per environment

- `dev`: Flask debug server, bind-mount for hot reload, Postgres exposed on host `DB_PORT_DEV`.
- `staging`: gunicorn, moderate container limits.
- `prod`: gunicorn with JSON access logs (`gunicorn.conf.py`), larger limits, Postgres persisted via `db_data_prod` volume.

## Environment variables

Defined in `.env.example`.

API/DB:
- `POSTGRES_USER` / `POSTGRES_PASSWORD` / `POSTGRES_DB`: database credentials and DB name.
- `DB_PORT_DEV`: host port mapping for `db-dev` (container stays on 5432).

Nginx:
- `HTTPS_PORT`: host port for HTTPS (default 443).

Gunicorn (staging/prod):
- `GUNICORN_WORKERS_STAGING`: workers for `api-staging`.
- `GUNICORN_WORKERS_PROD`, `GUNICORN_THREADS_PROD`, `GUNICORN_TIMEOUT_PROD`, `GUNICORN_LOG_LEVEL_PROD`: prod tuning.

Note: `DATABASE_URL` is set inside Compose for each `api-<env>` container.

## CI/CD (GitHub Actions)

Workflow: `.github/workflows/ci.yml`

Triggers:
- Pull requests: test + build + security scan (no push).
- Push to `main`: test + build + security scan + push to GHCR.

Stages:
- Test: installs `requirements-dev.txt` and runs `pytest -q`.
- Lint: runs `hadolint` on `Dockerfile`.
- Build: builds the image tagged as `ghcr.io/<owner>/<repo>:<sha>`.
- Scan: Trivy scans OS + Python library vulnerabilities; fails on `CRITICAL`.
- SBOM: Trivy emits a CycloneDX SBOM artifact.
- Push (main only): pushes `:<sha>` and `:latest`.

Secrets:
- Uses GitHub’s `GITHUB_TOKEN` for GHCR login; no registry credentials are stored in the repo.

## Design decisions

- Nginx terminates TLS so the API container can stay HTTP-only and simple.
- Single `docker-compose.yml` with profiles avoids duplicate configs for dev/staging/prod.
- Health checks + `depends_on: condition: service_healthy` reduce “race on startup”.
- Container hardening focuses on least-privilege (non-root image, dropped caps, read-only FS where safe).

Trade-offs:
- Self-signed certs cause browser warnings.
- “Prod” here is a local simulation (not a full production platform with real certs/ingress/secrets manager).

With more time:
- Add real integration tests (API + DB) in CI.
- Add secrets management guidance (e.g., GitHub Encrypted Secrets + environment protection rules).
- Add observability (structured app logs everywhere, metrics, tracing).

## Troubleshooting

Quick checks:

```bash
docker compose ps
curl -k https://branchloans.com/health
```

Common issues:
- HTTPS doesn’t resolve: hosts entry missing or wrong.
- You get HTML that redirects to `/lander`: you are not hitting your local Nginx; re-check your hosts/DNS resolution with `getent hosts branchloans.com`.
- TLS errors: cert files missing in `certs/` or not readable by Nginx.
- Port conflicts: change `HTTPS_PORT` or `DB_PORT_DEV` in the chosen `.env.<env>`.
- Startup issues: inspect logs:

```bash
docker compose logs -f nginx-dev
docker compose logs -f api-dev
docker compose logs -f db-dev
```

### Podman / SELinux notes (Linux)

If you are using Podman (or an external compose provider) and see mount permission errors, SELinux labeling may block bind-mounts.

- Quick signal in logs: `permission denied` while reading `/etc/nginx/certs/...`.
- Fix: add `:Z` to the bind mounts for `./certs` and `./nginx/default.conf.template` in `docker-compose.yml` (SELinux systems only).


Different Branch
