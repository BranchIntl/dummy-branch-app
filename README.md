# Branch Loan API - Containerized with HTTPS, Nginx, Postgres, and CI/CD

This project provides a production style local environment for the Branch Loan API. It includes Docker based containerization, HTTPS through nginx reverse proxy, Postgres integration, a DB aware health endpoint, and a GitHub Actions based CI pipeline.



---

## 1. Run the Application Locally

### Requirements  
- Docker and Docker Compose  
- WSL (Ubuntu)  
- Windows host file access  
- OpenSSL (included in WSL)

---

### Step 1: Generate HTTPS certificates

These files are for local use only. They are not committed to the repository.

```bash
mkdir -p docker/certs

openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout docker/certs/branchloans.key \
  -out docker/certs/branchloans.crt \
  -subj "/CN=branchloans.com/O=BranchLocal"
```

Check files:
```bash
ls docker/certs
```

---

### Step 2: Add hosts entry on Windows

Open PowerShell as Administrator:

```powershell
Add-Content -Path C:\Windows\System32\drivers\etc\hosts -Value "`n127.0.0.1 branchloans.com"
Add-Content -Path C:\Windows\System32\drivers\etc\hosts -Value "::1 branchloans.com"
```

---

### Step 3: Use the development environment file

```bash
ln -sf .env.dev .env
```

---

### Step 4: Start the application

```bash
docker compose up -d --build
```

---

### Step 5: Run migrations

```bash
docker compose exec api alembic upgrade head
```

---

### Step 6: Test the health endpoint

Self signed certs require -k in curl.

```bash
curl -k https://branchloans.com/health --resolve "branchloans.com:443:127.0.0.1"
```

Expected response:
```
{"status": "ok"}
```

---

### Step 7: Open in browser

Navigate to:

```
https://branchloans.com
```

Proceed through the certificate warning.

---

## 2. Switching Environments

This project uses environment specific configuration stored in three files.

| File | Purpose |
|------|---------|
| .env.dev | Local development |
| .env.staging | Staging configuration |
| .env.prod | Production configuration |

To switch:

Staging:
```bash
ln -sf .env.staging .env
```

Production:
```bash
ln -sf .env.prod .env
```

Restart:

```bash
docker compose down
docker compose up -d --build
```

---

## 3. Environment Variables Explained

| Variable | Description |
|----------|------------|
| FLASK_ENV | Flask environment mode |
| LOG_LEVEL | Log verbosity |
| POSTGRES_USER | Database user |
| POSTGRES_PASSWORD | Database password |
| POSTGRES_DB | Database name |
| DATABASE_URL | SQLAlchemy connection string |
| ENV | Environment name (dev, staging, production) |

---

## 4. CI and CD Pipeline Overview

The CI pipeline uses GitHub Actions.

### Test Stage
- Installs Python  
- Installs dependencies  
- Runs pytest if available  

### Build and Scan Stage
- Builds Docker image  
- Scans image using Trivy  
- Fails on HIGH or CRITICAL vulnerabilities  

### Push Stage
- Runs only on pushes to main  
- Pushes Docker images to GHCR  
- Tags include:
  - latest  
  - sha commit tag  

This ensures quality, security, and consistent container builds.

---

## 5. Architecture Diagram

```
                         Client Browser
               https://branchloans.com (HTTPS)
                               |
                               v
                       NGINX Reverse Proxy
                       TLS Termination Layer
                               |
                               v
                      Loan API (Flask App)
                               |
                               v
                         PostgreSQL Database
```

---

## 6. Troubleshooting Guide

### Nginx fails to start
Check:
```bash
docker compose logs nginx
```
Fix: Ensure certificate files exist in docker/certs and volume paths are correct.

---

### API cannot connect to DB
Check:
```bash
docker compose logs api
```
Fix: Check DB logs:
```bash
docker compose logs db
```

---

### Browser certificate warning
Expected due to self-signed certificate. Click Advanced then Proceed.

---

### Health check failing
Run migrations:
```bash
docker compose exec api alembic upgrade head
```

---

### Changes not updating
Restart:
```bash
docker compose down
docker compose up -d --build
```
## 6. Design Decisions

A detailed breakdown of architecture choices, trade offs, and improvement plans is available in this document:

👉 **See full design document:**  
**[DESIGN_DECISIONS.md](./Design_Decisions.md)**

This includes decisions about:  
- nginx  
- self signed certificates  
- Docker compose  
- CI/CD  
- health checks  
- environment management  
- future improvements  

---



---

