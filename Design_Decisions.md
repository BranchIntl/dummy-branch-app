# Design Decisions and Architecture Rationale

This document explains the reasoning behind major technical choices, the trade offs made, and what improvements would be prioritized with more time.

---

## 1. Nginx Reverse Proxy for HTTPS

### Decision  
Use nginx as a reverse proxy to terminate HTTPS and forward traffic to the Flask API.

### Reasoning  
- Matches real production topologies  
- Offloads TLS from the app  
- Central location for rate limiting, headers, and security rules  
- Allows clean separation between networking and application logic  

### Trade Off  
- Extra configuration required  
- Adds another container to maintain  

---

## 2. Self Signed Certificates

### Decision  
Use OpenSSL generated self signed certificates for local development.

### Reasoning  
- Fast and simple local HTTPS  
- No dependency on certificate authorities  
- No external services required  

### Trade Off  
- Browser shows a trust warning  
- curl requires -k to bypass verification  

---

## 3. Docker Compose Based Local Stack

### Decision  
Use Docker Compose to orchestrate API, nginx, and Postgres containers.

### Reasoning  
- Consistent local environment  
- Easy onboarding for other engineers  
- Mirrors multi container deployments used in production  
- Allows each component to be updated independently  

### Trade Off  
- Not as scalable as Kubernetes  
- Manual restarting required after changes  

---

## 4. Environment Based Config Files

### Decision  
Use separate environment files: .env.dev, .env.staging, .env.prod.

### Reasoning  
- Clear separation between environments  
- No risk of mixing dev and prod settings  
- Compatible with docker compose and CI pipelines  
- Easy switching through symbolic linking  

### Trade Off  
- Manual symlink switching required  
- Must avoid committing real production secrets  

---

## 5. GitHub Actions CI Pipeline

### Decision  
Use GitHub Actions for automated testing, Docker image building, and vulnerability scanning.

### Reasoning  
- Integrated directly with GitHub  
- Zero operational overhead  
- Guarantees no vulnerable images are pushed  
- Provides reproducible image builds  

### Trade Off  
- Pipeline runtime increases due to scanning  
- CD automation not included yet  

---

## 6. Database Aware Health Endpoint

### Decision  
Implement /health endpoint that performs a simple database query.

### Reasoning  
- True health of the application depends on database availability  
- Allows load balancers or orchestrators to detect and replace unhealthy containers  
- Helps debugging connection issues early  

### Trade Off  
- Requires DB availability to return success  
- Slight overhead on database  

---

## 7. Future Improvements

With additional time, the following upgrades would be implemented:

- Integration tests for API and DB  
- Redis caching for performance  
- Prometheus metrics and Grafana dashboards  
- Centralized logging with ELK or Loki  
- Helm chart for Kubernetes deployments  
- Automatic certificate rotation using Let’s Encrypt  
- Automated DB migrations in CI or startup  
- Canary or blue green deployments  
- Cloud based secrets management  

---

