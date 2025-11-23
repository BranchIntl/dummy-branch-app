# 🧩 DevOps Intern Take-Home Assignment 
## BranchLoans — Documentation

A complete guide for engineers to understand, run, test, and deploy this service.

---

## 📌 Table of Contents
- [Run Locally](#run-locally)
- [Switch Environments](#switch-environments)
- [Environment Variables](#environment-variables)
- [CI/CD Pipeline](#cicd-pipeline)
- [Architecture Diagram](#architecture-diagram)
- [Design Decisions](#design-decisions)
- [Example .env File](#example-env-file)

---

## 🕹️ Quick start

```bash
# 1) Build and start services
docker compose up -d --build

# 2) Run DB migrations
docker compose exec api alembic upgrade head

# 3) Seed dummy data (idempotent)
docker compose exec api python scripts/seed.py

# 4) Hit endpoints
curl http://localhost:8000/health
curl http://localhost:8000/api/loans
```

## 🚀 Run Locally

### 1️⃣ Clone the project
```bash
git clone <repo-url>
cd branchloans
```

### 2️⃣ Create virtual environment
```bash
python -m venv venv
source venv/bin/activate       # Linux/macOS
# Windows:
# .\venv\Scripts\Activate.ps1

pip install -r requirements.txt
```



### 3️⃣ Create `.env` file
Create a `.env` file in the root folder (example at end of this file).

### 4️⃣ Run migrations
```bash
chmod +x scripts/migrate.sh
./scripts/migrate.sh
```

(Optional) seed DB:
```bash
python scripts/seed.py
```

### 5️⃣ Run development server
```bash
export FLASK_ENV=development
python run.sh
```

Or run using Gunicorn:
```bash
./scripts/run_gunicorn.sh
```

### 6️⃣ Run with Docker Compose
```bash
docker compose up --build
```

Stop:
```bash
docker compose down
```

---

## 🌐 Switch Environments

### Using Docker Compose
```bash
# Staging
docker compose -f docker-compose.yml -f docker-compose.staging.yml up --build

# Production
docker compose -f docker-compose.yml -f docker-compose.prod.yml up --build
```

### Using different `.env` files
```bash
cp .env.staging .env
docker compose -f docker-compose.yml -f docker-compose.staging.yml up --build
```
```bash
cp .env.prod .env
docker compose -f docker-compose.yml -f docker-compose.prod.yml up --build
```
```bash
cp .env.dev .env
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build
```


---

## 🔧 Environment Variables

| Variable | Description |
|----------|-------------|
| FLASK_ENV | development / staging / production |
| SECRET_KEY | Flask session secret |
| DATABASE_URL | Postgres URL |
| DB_NAME | Database Name |
| DB_USER | Database UserName |
| DB_PASSWORD | Database Password |
| PORT | Database port |

---

## 🔄 CI/CD Pipeline

### 1. Test Stage
- Install dependencies  
- Run unit tests  
- Stop if any test fails  

### 2. Build Stage
- Build Docker image  
- Tag image with COMMIT_SHA or branch name  

### 3. Security Scan Stage
- Run Trivy for Scan  
- Fail pipeline on critical vulnerabilities  

### 4. Push to Registry
- Push Docker image to Git Hub Container Repo (GHCR) 

### 5. Deploy to Staging
- Use docker compose  
- Run smoke tests  

### 6. Manual Approval (optional)
- Use Repository Permissions and Policy (Optional)

### 7. Deploy to Production
- Apply DB migrations  
- Health + readiness checks  

Artifacts:
- container image  
- build tag  
- logs  
- test reports  

---

## 🏗 Architecture Diagram

```text
                         +----------------+
                         |   GitHub Repo  |
                         +--------+-------+
                                  |
                           Push / PR triggers
                                  |
                                  v
                      +-------------------------+
                      |   GitHub Actions (CI)   |
                      +----+--------+-----------+
                           |        |
      Testing With Trivy   |        |  Build & Push
                           |        v
                           |   +----------------+
                           |   | Docker Registry|
                           |   +----------------+
                           |            |
                           v            v
           +------------------------------------------+
           |  Deployment Environments (DockerCompose) |
           +---------+----------------+---------------+
                     |                |
             +-------v----+   +------v--------+
             | Flask API  |   |   Postgres     |
             | (Gunicorn) |   +---------------+
             +-------+----+
                     |
             +-------v-------+
             | Prometheus    |
             +-------+-------+
                     |
             +-------v-------+
             |   Grafana     |
             +---------------+
```

---

## 🧠 Design Decisions

### ✔ Why These Approaches
- Flask + Gunicorn → lightweight, easy to deploy  
- Docker → consistent environment  
- Alembic → structured DB migrations  
- Prometheus + Grafana → strong monitoring
  
### 🤔 Why not hardcode DATABASE_URL?
- Hardcoding makes secrets duplicate & error-prone.
We prefer assembling connection strings from DB_* variables or having secrets injected by the orchestrator.
### 💡 Why separate compose files for staging/prod?
- Keeps base config for local dev, while overlays allow you to change ports, volumes, certs, replica counts and resource constraints for staging/prod.


---

### ✔ Trade-offs Considered
- Flask (simple) vs FastAPI (async performance)
- SQLite for dev vs Postgres for production
- Compose (simple) vs K8s (robust)
- .env files vs secure secret manager

---

### ✔ Improvements With More Time
- Add complete testing (unit + integration + E2E)  
- Add OpenTelemetry tracing  
- Implement blue/green deployments  
- Harden Docker image (non-root)  
- Add autoscaling  
- Integrate cloud secret manager  

---

## 📎 Example `.env` File

```env
FLASK_ENV=development
SECRET_KEY=my-secret-key
FLASK_ENV=development
DB_USER=postgres
DB_PASSWORD=devpass
DB_NAME=microloans_dev
DB_PORT=5432

```

---

## ✅ End of README.md

