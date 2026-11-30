# Project TicketDesk - Dockerization Guide

This guide explains how to build, run, and manage the containerized TicketDesk application using Docker and Docker Compose.

---

## 1. Overview of Docker Configuration Files

The project includes three core Docker configuration files in the root repository directory:

| File | Purpose | Key Configurations |
| :--- | :--- | :--- |
| [`Dockerfile`](../Dockerfile) | Production image blueprint for the FastAPI application. | Python 3.12-slim base, non-root user `ticketdesk` (UID 1000), healthcheck probe, unbuffered logging. |
| [`.dockerignore`](../.dockerignore) | Excludes unnecessary files from the build context. | Ignores `.git`, `.venv`, `.env`, local `.db` files, Terraform states, and documentation to keep image small and secure. |
| [`docker-compose.yml`](../docker-compose.yml) | Multi-container local orchestration stack. | Launches both the `app` container (port 8000) and a local `db` container running PostgreSQL 15 (port 5432). |

---

## 2. Prerequisites

Ensure Docker Desktop is installed and running on your system:
* Open **Docker Desktop** from your Windows Start menu or desktop shortcut.
* Verify Docker is running by executing:
  ```powershell
  docker --version
  docker compose version
  ```

---

## 3. Quick Start with Docker Compose (Recommended)

Docker Compose automatically spins up both the **TicketDesk application** and a **PostgreSQL 15 database** in a connected private network.

### Step 1: Start the Entire Stack
Run the following command from the project root:
```powershell
docker compose up --build -d
```
* `--build`: Builds the Docker image fresh using the Dockerfile.
* `-d`: Runs the containers in detached (background) mode.

### Step 2: Check Container Status
```powershell
docker compose ps
```
Both `ticketdesk-app` and `ticketdesk-db` should show a status of `Up` and `healthy`.

### Step 3: View Real-Time Logs
```powershell
docker compose logs -f app
```

### Step 4: Open the Application in Your Browser
Open your browser and navigate to:
```
http://localhost:8000
```
Default Administrator credentials seeded in Docker:
* **Username**: `admin`
* **Password**: `ChangeMeAdminPass123!`

### Step 5: Verify Application Health
```powershell
curl -i http://localhost:8000/health
```
Expected output:
```json
HTTP/1.1 200 OK
{"status":"healthy","service":"ticketdesk"}
```

### Step 6: Stop the Stack
To stop the containers while preserving database data:
```powershell
docker compose down
```
To stop the containers and delete the database volume (clean reset):
```powershell
docker compose down -v
```

---

## 4. Running Standalone (Without Compose)

If you already have a local SQLite database or an external PostgreSQL instance (such as Amazon RDS), you can run just the application container:

### Step 1: Build the Image
```powershell
docker build -t ticketdesk:latest .
```

### Step 2: Run the Container
```powershell
docker run -d \
  --name ticketdesk-app \
  -p 8000:8000 \
  -e SECRET_KEY="ticketdesk-docker-standalone-secret-key-min32bytes!" \
  -e SEED_DEMO_ACCOUNTS="true" \
  ticketdesk:latest
```

---

## 5. Security & Best Practices Implemented

* **Non-Root Execution**: The application runs under user `ticketdesk` (UID 1000). If the application is ever compromised, the attacker has no root host access.
* **Minimal Base Image**: Uses `python:3.12-slim`, significantly reducing container attack surface compared to standard OS images.
* **Automated Health Probes**: Includes a Docker `HEALTHCHECK` checking `http://localhost:8000/health` every 30 seconds for automatic container orchestration recovery.
* **Persistent Volumes**: Database state and uploaded attachments are saved in named Docker volumes (`ticketdesk-pgdata` and `ticketdesk-uploads`) so data is never lost on restart.

---

## 6. Cloud Deployment Roadmap (AWS ECS / ECR)

For production deployment on AWS:
1. **Push to Amazon ECR**:
   ```bash
   aws ecr get-login-password --region ap-south-1 | docker login --username AWS --password-stdin <ACCOUNT_ID>.dkr.ecr.ap-south-1.amazonaws.com
   docker tag ticketdesk:latest <ACCOUNT_ID>.dkr.ecr.ap-south-1.amazonaws.com/ticketdesk:latest
   docker push <ACCOUNT_ID>.dkr.ecr.ap-south-1.amazonaws.com/ticketdesk:latest
   ```
2. **Deploy on AWS ECS Fargate or App Runner**: Point the task definition or App Runner service to the ECR image URI and inject the `DATABASE_URL` pointing to the private Amazon RDS instance.

