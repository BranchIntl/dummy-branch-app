# Branch Loans API - Production-Ready Containerized Application

A production-ready REST API for microloans management, built with Flask, SQLAlchemy, PostgreSQL, and containerized with Docker. This application includes multi-environment support, CI/CD pipelines, HTTPS support, and comprehensive observability features.

## Table of Contents

- [Architecture](#architecture)
- [Quick Start](#quick-start)
- [Environment Setup](#environment-setup)
- [HTTPS Configuration](#https-configuration)
- [Multi-Environment Configuration](#multi-environment-configuration)
- [CI/CD Pipeline](#cicd-pipeline)
- [Observability (Prometheus & Grafana)](#observability-prometheus--grafana)
- [API Endpoints](#api-endpoints)
- [Environment Variables](#environment-variables)
- [Design Decisions](#design-decisions)
- [Troubleshooting](#troubleshooting)

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Internet                              │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ HTTPS (443)
                       │
            ┌──────────▼──────────┐
            │   Nginx (Reverse    │
            │   Proxy + SSL)      │
            └──────────┬──────────┘
                       │
                       │ HTTP (8000)
                       │
            ┌──────────▼──────────┐
            │   Flask API         │
            │   (Gunicorn)        │
            │   /metrics         │
            └──────────┬──────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
        │ PostgreSQL   │ Prometheus   │ Grafana
        │              │              │
┌───────▼──────┐ ┌─────▼─────┐ ┌─────▼─────┐
│ PostgreSQL DB│ │ Prometheus│ │  Grafana  │
│ (Persistent) │ │ (Metrics) │ │(Dashboards)│
└──────────────┘ └───────────┘ └───────────┘
```

### Component Overview

- **Nginx**: Reverse proxy handling HTTPS termination, SSL certificates, and routing
- **Flask API**: Python application serving REST endpoints with Gunicorn
- **PostgreSQL**: Persistent database for loan data
- **Prometheus**: Metrics collection and storage
- **Grafana**: Metrics visualization and dashboards
- **Docker Compose**: Orchestration for multi-container setup

## Quick Start

### Prerequisites

- Docker and Docker Compose installed
- OpenSSL (for generating SSL certificates)
- Git

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd dummy-branch-app
```

### Step 2: Generate SSL Certificates

```bash
cd nginx
chmod +x generate-ssl.sh
./generate-ssl.sh
cd ..
```

This creates self-signed SSL certificates in `nginx/ssl/` directory.

### Step 3: Configure Local Domain (macOS/Linux)

Add the following line to `/etc/hosts`:

```bash
sudo sh -c 'echo "127.0.0.1 branchloans.com www.branchloans.com" >> /etc/hosts'
```

**Note**: On Windows, edit `C:\Windows\System32\drivers\etc\hosts` with administrator privileges.

### Step 4: Start the Application

**Development Environment:**
```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d --build
```

**Staging Environment:**
```bash
docker compose -f docker-compose.yml -f docker-compose.staging.yml up -d --build
```

**Production Environment:**
```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
```

### Step 5: Run Database Migrations

```bash
docker compose exec api alembic upgrade head
```

### Step 6: Seed Dummy Data (Optional)

```bash
docker compose exec api python scripts/seed.py
```

### Step 7: Access the API

Open your browser and navigate to:
- **HTTPS**: https://branchloans.com/health
- **HTTP** (redirects to HTTPS): http://branchloans.com/health

**Note**: Your browser will show a security warning for the self-signed certificate. Click "Advanced" → "Proceed to branchloans.com" to continue.

### Step 8: Test the API

```bash
# Health check
curl -k https://branchloans.com/health

# List all loans
curl -k https://branchloans.com/api/loans

# Get loan statistics
curl -k https://branchloans.com/api/stats
```

## Environment Setup

### Environment Files

The application uses environment variables for configuration. Create a `.env` file in the root directory:

```bash
cp .env.example .env
```

Edit `.env` with your specific values. See [Environment Variables](#environment-variables) for details.

## HTTPS Configuration

### SSL Certificate Generation

The application uses self-signed certificates for local development. The `nginx/generate-ssl.sh` script creates:

- `nginx/ssl/cert.pem`: SSL certificate
- `nginx/ssl/key.pem`: Private key

These certificates are valid for 365 days and include:
- Common Name: `branchloans.com`
- Subject Alternative Names: `branchloans.com`, `www.branchloans.com`, `localhost`, `127.0.0.1`

### Production SSL Certificates

For production, replace self-signed certificates with certificates from:
- Let's Encrypt (free, automated)
- Commercial CA (e.g., DigiCert, GlobalSign)

Update `nginx/nginx.conf` to point to production certificates.

## Multi-Environment Configuration

The application supports three environments using Docker Compose override files:

### Development Environment

**Features:**
- Hot reload enabled (code changes reflect immediately)
- Debug logging
- Smaller resource limits
- Volume mounts for live code editing

**Usage:**
```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d
```

**Configuration:**
- Database: 512MB memory, 0.5 CPU
- API: 512MB memory, 1 CPU
- Logging: DEBUG level, text format
- Hot reload: Enabled

### Staging Environment

**Features:**
- Mimics production closely
- Standard logging
- Medium resource limits
- No hot reload

**Usage:**
```bash
docker compose -f docker-compose.yml -f docker-compose.staging.yml up -d
```

**Configuration:**
- Database: 1GB memory, 1 CPU
- API: Standard memory, 4 workers
- Logging: INFO level, JSON format
- Hot reload: Disabled

### Production Environment

**Features:**
- Optimized settings
- Structured JSON logging
- Larger resource limits
- Health checks
- Data persistence

**Usage:**
```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

**Configuration:**
- Database: 2GB memory, 2 CPU
- API: 1GB memory, 2 CPU, 4 workers
- Logging: INFO level, JSON format
- Health checks: Enhanced intervals
- Data persistence: Named volumes

### Switching Between Environments

1. **Stop current environment:**
   ```bash
   docker compose down
   ```

2. **Start new environment:**
   ```bash
   docker compose -f docker-compose.yml -f docker-compose.<env>.yml up -d
   ```

3. **View logs:**
   ```bash
   docker compose logs -f api
   ```

## CI/CD Pipeline

The CI/CD pipeline is implemented using GitHub Actions and includes four stages:

### Pipeline Stages

1. **Test Stage**
   - Runs Python tests (if available)
   - Validates application initialization
   - Fails pipeline on test failures

2. **Build Stage**
   - Builds Docker image using Buildx
   - Tags image with branch name, commit SHA, and `latest` (for main branch)
   - Uses build cache for faster builds
   - Only pushes on `push` events (not PRs)

3. **Security Scan Stage**
   - Scans Docker image using Trivy
   - Checks for CRITICAL and HIGH vulnerabilities
   - Uploads results to GitHub Security tab
   - Fails pipeline on critical vulnerabilities

4. **Push Stage**
   - Pushes image to GitHub Container Registry (ghcr.io)
   - Only runs on pushes to `main` branch
   - Tags with commit SHA and `latest`

### Pipeline Triggers

- **Push to main**: Runs all stages and pushes image
- **Pull Requests**: Runs test and build stages (no push)

### Secrets Management

The pipeline uses GitHub's built-in secrets:

- `GITHUB_TOKEN`: Automatically provided by GitHub Actions
- No additional secrets required for public repositories

**For private repositories or custom registries:**

1. Go to Repository Settings → Secrets and variables → Actions
2. Add secrets:
   - `DOCKER_USERNAME`: Container registry username
   - `DOCKER_PASSWORD`: Container registry password/token

### Viewing Pipeline Results

1. Go to the "Actions" tab in GitHub
2. Click on a workflow run to see detailed logs
3. Security scan results appear in the "Security" tab

## Observability (Prometheus & Grafana)

The application includes comprehensive observability with Prometheus for metrics collection and Grafana for visualization.

### Prometheus Metrics

The Flask API exposes metrics at the `/metrics` endpoint in Prometheus format. The following metrics are collected:

- **`http_requests_total`**: Total number of HTTP requests (counter)
  - Labels: `method`, `endpoint`, `status`
- **`http_request_duration_seconds`**: HTTP request duration histogram
  - Labels: `method`, `endpoint`
  - Buckets: 0.005s to 10s
- **`http_request_size_bytes`**: HTTP request size histogram
  - Labels: `method`, `endpoint`
- **`http_response_size_bytes`**: HTTP response size histogram
  - Labels: `method`, `endpoint`

### Accessing Prometheus

**URL**: http://localhost:9090

**Features:**
- Query metrics using PromQL
- View targets and their status
- Explore metrics in the expression browser
- Configure alerting rules (future enhancement)

**Example Queries:**
```promql
# Request rate
rate(http_requests_total[5m])

# 95th percentile latency
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))

# Error rate (5xx)
sum(rate(http_requests_total{status=~"5.."}[5m]))
```

### Accessing Grafana

**URL**: http://localhost:3000

**Default Credentials:**
- Username: `admin`
- Password: `admin` (change on first login)

**Features:**
- Pre-configured Prometheus data source
- Pre-built "Branch Loans API Metrics" dashboard
- Real-time metrics visualization
- Customizable dashboards

### Grafana Dashboard

The dashboard includes:

1. **HTTP Requests Rate**: Requests per second by method and endpoint
2. **HTTP Request Duration**: p95 and p50 latency percentiles
3. **HTTP Status Codes**: Request distribution by status code
4. **Total HTTP Requests**: Total requests in the last hour
5. **Error Rate**: 5xx error rate monitoring
6. **Response Size**: Average response size over time
7. **Request Size**: Average request size over time

### Starting Prometheus & Grafana

Prometheus and Grafana are automatically started with the main docker-compose setup:

```bash
# Start all services including Prometheus and Grafana
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d

# Or for production
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

**Services:**
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000

### Configuration

**Prometheus Configuration**: `prometheus/prometheus.yml`
- Scrape interval: 15s
- Scrapes API metrics from `api:8000/metrics`
- Data retention: 30 days

**Grafana Configuration**: 
- Data source: `grafana/provisioning/datasources/prometheus.yml`
- Dashboards: `grafana/provisioning/dashboards/dashboard.yml`
- Dashboard JSON: `grafana/dashboards/branch-loans-dashboard.json`

### Data Persistence

Both Prometheus and Grafana use Docker volumes for data persistence:
- `prometheus_data`: Stores Prometheus time-series data
- `grafana_data`: Stores Grafana dashboards, users, and settings

Data persists across container restarts.

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `PROMETHEUS_PORT` | `9090` | Prometheus web UI port |
| `GRAFANA_PORT` | `3000` | Grafana web UI port |
| `GRAFANA_ADMIN_USER` | `admin` | Grafana admin username |
| `GRAFANA_ADMIN_PASSWORD` | `admin` | Grafana admin password |

**⚠️ Security Note**: Change Grafana admin credentials in production!

## API Endpoints

### Health Check

```http
GET /health
```

Returns API and database health status.

**Response:**
```json
{
  "status": "ok",
  "checks": {
    "api": "ok",
    "database": "ok"
  }
}
```

**Status Codes:**
- `200`: All checks passed
- `503`: Database connection failed

### List Loans

```http
GET /api/loans
```

Returns all loans, ordered by creation date (newest first).

**Response:**
```json
[
  {
    "id": "uuid",
    "borrower_id": "usr_india_001",
    "amount": "12500.00",
    "currency": "INR",
    "status": "pending",
    "term_months": 6,
    "interest_rate_apr": "24.00",
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
  }
]
```

### Get Loan by ID

```http
GET /api/loans/:id
```

Returns a specific loan by UUID.

**Response:** Same as list loans (single object)

**Status Codes:**
- `200`: Loan found
- `400`: Invalid UUID format
- `404`: Loan not found

### Create Loan

```http
POST /api/loans
Content-Type: application/json
```

Creates a new loan application.

**Request Body:**
```json
{
    "borrower_id": "usr_india_999",
    "amount": 12000.50,
    "currency": "INR",
    "term_months": 6,
    "interest_rate_apr": 24.0
}
```

**Response:** `201 Created` with loan object

**Validation:**
- `amount`: 0 < amount ≤ 50000
- `currency`: 3 characters
- `term_months`: Optional, must be ≥ 1
- `interest_rate_apr`: Optional, 0 ≤ rate ≤ 100

### Get Statistics

```http
GET /api/stats
```

Returns aggregate loan statistics.

**Response:**
```json
{
  "total_loans": 5,
  "total_amount": 123900.00,
  "avg_amount": 24780.00,
  "by_status": {
    "pending": 1,
    "approved": 1,
    "rejected": 1,
    "disbursed": 1,
    "repaid": 1
  },
  "by_currency": {
    "INR": 2,
    "KES": 1,
    "NGN": 1,
    "VND": 1
  }
}
```

### Metrics Endpoint

```http
GET /metrics
```

Returns Prometheus-formatted metrics.

**Response:** Prometheus metrics in text format

**Content-Type:** `text/plain; version=0.0.4; charset=utf-8`

**Example:**
```
# HELP http_requests_total Total number of HTTP requests
# TYPE http_requests_total counter
http_requests_total{endpoint="health",method="GET",status="200"} 42.0
# HELP http_request_duration_seconds HTTP request duration in seconds
# TYPE http_request_duration_seconds histogram
http_request_duration_seconds_bucket{endpoint="health",method="GET",le="0.005"} 10.0
...
```

## Environment Variables

### Application Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `FLASK_ENV` | `development` | Flask environment (development, staging, production) |
| `PORT` | `8000` | API port (internal) |
| `LOG_LEVEL` | `INFO` | Logging level (DEBUG, INFO, WARNING, ERROR) |
| `LOG_FORMAT` | `json` | Log format (json, text) |

### Database Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `POSTGRES_USER` | `postgres` | PostgreSQL username |
| `POSTGRES_PASSWORD` | `postgres` | PostgreSQL password |
| `POSTGRES_DB` | `microloans` | Database name |
| `DATABASE_URL` | Auto-generated | Full database connection string |
| `DB_PORT` | `5432` | PostgreSQL port (host mapping) |

### Nginx Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `NGINX_HTTP_PORT` | `80` | HTTP port (redirects to HTTPS) |
| `NGINX_HTTPS_PORT` | `443` | HTTPS port |

### Observability Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `PROMETHEUS_PORT` | `9090` | Prometheus web UI port |
| `GRAFANA_PORT` | `3000` | Grafana web UI port |
| `GRAFANA_ADMIN_USER` | `admin` | Grafana admin username |
| `GRAFANA_ADMIN_PASSWORD` | `admin` | Grafana admin password |

### Resource Limits

| Variable | Default | Description |
|----------|---------|-------------|
| `DB_CPU_LIMIT` | `0.5` | Database CPU limit |
| `DB_MEMORY_LIMIT` | `512M` | Database memory limit |
| `API_CPU_LIMIT` | `1` | API CPU limit |
| `API_MEMORY_LIMIT` | `512M` | API memory limit |

### Health Check Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `DB_HEALTHCHECK_INTERVAL` | `5s` | Database health check interval |
| `API_HEALTHCHECK_INTERVAL` | `30s` | API health check interval |
| `API_HEALTHCHECK_START_PERIOD` | `40s` | Grace period before health checks start |

## Design Decisions

### Containerization Strategy

**Why Docker Compose?**
- Simplifies multi-container orchestration
- Consistent environment across dev/staging/prod
- Easy dependency management (database, API, nginx)
- Volume management for data persistence

**Why Nginx as Reverse Proxy?**
- SSL/TLS termination at the edge
- Better performance and security
- Easy to add rate limiting, caching, etc.
- Industry standard for production deployments

### Multi-Environment Approach

**Why Override Files?**
- Single base configuration reduces duplication
- Environment-specific overrides are explicit
- Easy to add new environments
- Clear separation of concerns

**Why Resource Limits?**
- Prevents resource exhaustion
- Ensures predictable performance
- Production-ready best practice
- Allows resource planning

### Logging Strategy

**Why Structured JSON Logging?**
- Easy to parse and search (ELK, Splunk, etc.)
- Machine-readable format
- Includes request context (request ID, method, path)
- Standard in production environments

**Why Request IDs?**
- Enables request tracing across services
- Essential for debugging distributed systems
- Included in all log entries

### CI/CD Pipeline Design

**Why GitHub Actions?**
- Native GitHub integration
- Free for public repositories
- Easy secret management
- Large ecosystem of actions

**Why Trivy for Security Scanning?**
- Open-source and free
- Comprehensive vulnerability database
- Fast scanning
- Integrates with GitHub Security

**Why Multi-Stage Pipeline?**
- Early failure detection (tests before build)
- Security scanning before deployment
- Clear separation of concerns
- Easy to add new stages

### Trade-offs Considered

1. **Self-Signed Certificates vs. Let's Encrypt**
   - **Chosen**: Self-signed for local dev
   - **Trade-off**: Browser warnings vs. simplicity
   - **Production**: Use Let's Encrypt or commercial CA

2. **Docker Compose vs. Kubernetes**
   - **Chosen**: Docker Compose
   - **Trade-off**: Simpler setup vs. scalability
   - **Future**: Migrate to Kubernetes for scale

3. **JSON Logging vs. Text Logging**
   - **Chosen**: Configurable (JSON for prod, text for dev)
   - **Trade-off**: Readability vs. machine parsing
   - **Solution**: Environment-based configuration

4. **Health Check Endpoint**
   - **Chosen**: Database connectivity check
   - **Trade-off**: Simplicity vs. comprehensive checks
   - **Future**: Add more checks (Redis, external APIs)

## Troubleshooting

### Common Issues

#### 1. SSL Certificate Warnings

**Problem**: Browser shows "Not Secure" or certificate warning.

**Solution**: 
- This is expected for self-signed certificates
- Click "Advanced" → "Proceed to branchloans.com"
- For production, use Let's Encrypt or commercial CA

#### 2. Cannot Access branchloans.com

**Problem**: Browser cannot resolve `branchloans.com`.

**Solution**:
```bash
# Check /etc/hosts (macOS/Linux)
cat /etc/hosts | grep branchloans

# Add if missing
sudo sh -c 'echo "127.0.0.1 branchloans.com www.branchloans.com" >> /etc/hosts'

# On Windows, edit C:\Windows\System32\drivers\etc\hosts
```

#### 3. Database Connection Errors

**Problem**: API cannot connect to database.

**Solution**:
```bash
# Check database is running
docker compose ps db

# Check database logs
docker compose logs db

# Verify database is healthy
docker compose exec db pg_isready -U postgres

# Restart database
docker compose restart db
```

#### 4. Port Already in Use

**Problem**: Error "port is already allocated".

**Solution**:
```bash
# Find process using port
lsof -i :80
lsof -i :443
lsof -i :8000

# Kill process or change ports in docker-compose.yml
```

#### 5. Health Check Failing

**Problem**: Health check returns 503.

**Solution**:
```bash
# Check API logs
docker compose logs api

# Check database connectivity from API container
docker compose exec api python -c "from app.db import engine; from sqlalchemy import text; conn = engine.connect(); print(conn.execute(text('SELECT 1')).scalar())"

# Verify health endpoint manually
docker compose exec api curl http://localhost:8000/health
```

#### 6. Migrations Not Running

**Problem**: Database schema not updated.

**Solution**:
```bash
# Check current migration version
docker compose exec api alembic current

# Run migrations
docker compose exec api alembic upgrade head

# Check migration history
docker compose exec api alembic history
```

#### 7. Hot Reload Not Working (Development)

**Problem**: Code changes not reflected.

**Solution**:
```bash
# Ensure using dev compose file
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d

# Check volume mounts
docker compose exec api ls -la /app/app

# Restart API
docker compose restart api
```

#### 8. CI/CD Pipeline Failing

**Problem**: Pipeline fails at security scan.

**Solution**:
- Review Trivy scan results in GitHub Security tab
- Update base image or dependencies
- Review Dockerfile for security best practices

**Problem**: Pipeline fails at build.

**Solution**:
- Check Dockerfile syntax
- Verify all files are present (check .dockerignore)
- Review build logs in GitHub Actions

### Checking Application Status

```bash
# Check all containers
docker compose ps

# Check API health
curl -k https://branchloans.com/health

# View API logs
docker compose logs -f api

# View database logs
docker compose logs -f db

# View nginx logs
docker compose logs -f nginx

# Check resource usage
docker stats
```

### Database Management

```bash
# Connect to database
docker compose exec db psql -U postgres -d microloans

# Backup database
docker compose exec db pg_dump -U postgres microloans > backup.sql

# Restore database
docker compose exec -T db psql -U postgres microloans < backup.sql

# Reset database (WARNING: Deletes all data)
docker compose down -v
docker compose up -d
docker compose exec api alembic upgrade head
```

## Additional Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Nginx Documentation](https://nginx.org/en/docs/)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)

## License

This project is provided as-is for assessment purposes.
