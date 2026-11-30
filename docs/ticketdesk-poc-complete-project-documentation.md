# Virtusa TicketDesk POC: Comprehensive Technical Project Documentation

**Project:** Virtusa Cloud Incubator — TicketDesk IT Support POC  
**Repository:** [https://github.com/AIJAY-G/project-ticketdesk](https://github.com/AIJAY-G/project-ticketdesk)  
**Target AWS Region:** `ap-south-1` (Asia Pacific - Mumbai)  
**Target Environment:** Amazon EC2 (`i-06b006e5c734c07b2`) + Amazon RDS PostgreSQL + Amazon S3 + AWS Lambda  
**Document Classification:** Technical Evaluation & Engineering Comprehensive Report  
**Project Deadline:** November 22, 2026  
**Document Version:** 1.0 (Production Merged State — Commit `9aad092`)  

---

## Table of Contents
1. [Executive Summary & Project Overview](#1-executive-summary--project-overview)
2. [Complete System Architecture](#2-complete-system-architecture)
3. [Team Organization & Detailed 3-Member Contribution Breakdown](#3-team-organization--detailed-3-member-contribution-breakdown)
4. [AWS Cloud Services Technical Deep-Dive](#4-aws-cloud-services-technical-deep-dive)
5. [Application Architecture & Data Layer](#5-application-architecture--data-layer)
6. [Serverless Operations & Event-Driven Processing](#6-serverless-operations--event-driven-processing)
7. [Comprehensive Security Architecture](#7-comprehensive-security-architecture)
8. [End-to-End Implementation Procedure](#8-end-to-end-implementation-procedure)
9. [Automated CI/CD Pipeline & Quality Assurance](#9-automated-cicd-pipeline--quality-assurance)
10. [Test Execution & Verification Evidence](#10-test-execution--verification-evidence)
11. [Production Deployment, Service Hosting & Rollback Strategy](#11-production-deployment-service-hosting--rollback-strategy)
12. [Critical Technical Challenges & Engineering Solutions](#12-critical-technical-challenges--engineering-solutions)
13. [Complete Git Commit & Pull Request Release History](#13-complete-git-commit--pull-request-release-history)
14. [Evaluator Technical Viva & Interview Preparation (20 Questions & Answers)](#14-evaluator-technical-viva--interview-preparation-20-questions--answers)
15. [Visual Evidence & Screenshot Placement Checklist](#15-visual-evidence--screenshot-placement-checklist)
16. [Project Limitations & Production Roadmap](#16-project-limitations--production-roadmap)

---

## 1. Executive Summary & Project Overview

### 1.1 Project Mission
The **Virtusa TicketDesk POC** is an enterprise-grade cloud-native IT ticketing and support automation platform. Built as a collaborative capstone demonstration by a 3-person engineering team, the project demonstrates how modern cloud architecture, Infrastructure as Code (IaC), event-driven serverless processing, and production deployment automation solve enterprise operational challenges.

### 1.2 Core Capabilities
- **FastAPI / Uvicorn Backend**: High-performance RESTful API enforcing Role-Based Access Control (RBAC), password hashing via PBKDF2, and JWT token authentication.
- **Dynamic Single-Page Application (SPA)**: Lightweight HTML5, CSS3, and JavaScript frontend enabling ticket creation, real-time audit trail inspection, user administration, and secure attachment downloads.
- **Private Amazon RDS PostgreSQL**: Fully managed, encrypted relational storage hosted in isolated private database subnets with strict security group chaining.
- **Amazon S3 Attachment Storage**: Encrypted, private object store utilizing dynamic, time-limited presigned URLs with custom `ResponseContentDisposition` headers to eliminate browser CORS errors.
- **AWS Lambda Serverless Processor**: Event-driven Python Lambda function triggered automatically on S3 attachment uploads to parse metadata, decode keys, classify MIME categories, and generate structured CloudWatch audit logs.
- **Zero-Inbound Security Posture**: Production Amazon EC2 instance with zero public inbound ports, administered and accessed securely through AWS Systems Manager (SSM) Session Manager port-forwarding tunnels.
- **Hardened Host Deployment**: Nginx reverse proxy buffering client requests and enforcing security headers, coupled with a `systemd` service running under process sandboxing (`ProtectHome=true`, `ProtectSystem=full`, `PrivateTmp=true`).

---

## 2. Complete System Architecture

The following diagram illustrates the complete, integrated cloud architecture of the TicketDesk platform:

```mermaid
flowchart TD
    subgraph ClientLayer ["Client & Management Layer"]
        Browser["User / Admin Browser\n(http://localhost:8081)"]
        SSMTunnel["AWS SSM Port Forwarding Tunnel\n(AWS-StartPortForwardingSession 8081:80)"]
    end

    subgraph AWSCloud ["AWS Cloud: ap-south-1 (Mumbai)"]
        subgraph VPC ["Custom Amazon VPC: 10.0.0.0/16 (vpc-0f94f37ed0d7f21c)"]
            IGW["Internet Gateway"]

            subgraph PublicSubnet ["Public Subnet: 10.0.1.0/24 (ap-south-1a)"]
                subgraph EC2Host ["Amazon EC2 Application Host (i-06b006e5c734c07b2)"]
                    SSMAgent["SSM Agent"]
                    Nginx["Nginx Reverse Proxy\n(Port 80)"]
                    Uvicorn["systemd: ticketdesk.service\nFastAPI Application (127.0.0.1:8000)"]
                end
            end

            subgraph PrivateSubnets ["Private Database Subnets (10.0.2.0/24 & 10.0.3.0/24)"]
                RDS["Amazon RDS PostgreSQL 15.19\n(ticketdesk-poc-db)\nPrivate Port: 5432 (SSL Required)"]
            end
        end

        subgraph StorageLayer ["Object Storage & Serverless Processing"]
            S3["Amazon S3 Bucket\n(ticketdesk-poc-attachments-...)\nAES-256 SSE / Public Blocked"]
            Lambda["AWS Lambda Function\n(ticketdesk-poc-attachment-processor)\nPython 3.12 Runtime"]
            CWLogs["CloudWatch Log Groups\n(/aws/lambda/ticketdesk-...)"]
            IAM["AWS IAM Instance Profile\n(ticketdesk-poc-ec2-instance-profile)"]
        end
    end

    Browser -->|"HTTP Request"| SSMTunnel
    SSMTunnel -->|"Encrypted WebSocket"| SSMAgent
    SSMAgent -->|"Localhost:80"| Nginx
    Nginx -->|"Proxy 127.0.0.1:8000"| Uvicorn
    Uvicorn -->|"Encrypted SQL (Port 5432)"| RDS
    Uvicorn -->|"IAM Instance Profile"| IAM
    Uvicorn -.->|"Presigned URL Generation (Expires: 900s)"| S3
    Browser ==>|"Direct Anchor Download (HTTPS)"| S3
    S3 -->|"S3:ObjectCreated:* Event"| Lambda
    Lambda -->|"Structured JSON Audit Events"| CWLogs
    IGW --- PublicSubnet
```

---

> [!NOTE]
> ### [IMAGE PLACEHOLDER 1: Overall Architecture Diagram]
> **Suggested Screenshot:** Visual export of the architecture diagram above, or AWS Application Composer / CloudFormation designer view of the provisioned VPC, EC2, RDS, S3, and Lambda resources.  
> **Dimensions:** Full Width, Centered.

---

## 3. Team Organization & Detailed 3-Member Contribution Breakdown

The project was executed by three specialized engineers who each owned distinct layers of the technology stack while collaborating on cross-tier integration:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       Virtusa TicketDesk POC Team                           │
├──────────────────────────┬──────────────────────────┬───────────────────────┤
│    Member 1: Aijay       │   Member 2: Layanya      │  Member 3: Vasantha   │
│  Application Lead & CI   │ Serverless Operations    │ Cloud Infra & DevOps  │
├──────────────────────────┼──────────────────────────┼───────────────────────┤
│ • FastAPI Core Engine    │ • Lambda Processor Code  │ • Modular Terraform   │
│ • Single-Page UI (SPA)   │ • S3 Event Notifications │ • VPC, Subnets, IGW   │
│ • Database Models & Auth │ • S3 Key URL Decoding    │ • RDS PostgreSQL IaC  │
│ • PBKDF2 & JWT Security  │ • Structured JSON Logs   │ • S3 Bucket & IAM IaC │
│ • GitHub Actions CI/CD   │ • Offline Validation Run │ • EC2 Systemd Service │
│ • SSM Access Security    │ • Lambda Ops Runbook     │ • Nginx Reverse Proxy │
│ • S3 Force-Destroy Rule  │ • Batch Error Isolation  │ • Install & Rollback  │
│                          │                          │ • S3 CORS Download Fix│
└──────────────────────────┴──────────────────────────┴───────────────────────┘
```

---

### 3.1 Member 1: Aijay Ramanujam G (`aijay` / `AIJAY RAMANUJAM G`)
**Primary Role:** Lead Application Developer & Security Integration Engineer  
**Commits Authored / Merged:** `93f8853`, `1e6ceaa`, `000b123`, `db62bba`, `1dce1c3`, `a68411d`, `8779908`, `a61218c`, `fdbc7ff`, `53d4126`, `c38d687`, `5954628`, `b33bcdb`, `457f57d`

#### Key Contributions & Deliverables:
1. **Core Application Architecture (`app/main.py`, `app/models.py`, `app/database.py`)**:
   - Designed and built the complete FastAPI RESTful application.
   - Built SQLAlchemy ORM models (`Ticket`, `User`, `AuditLog`) with foreign key constraints, relationship mapping, and timestamp tracking.
   - Implemented database engine configuration supporting PostgreSQL with connection pooling and `sslmode=require`.
2. **Frontend Single-Page Application (`app/static/index.html`)**:
   - Developed dynamic HTML5/CSS3/JavaScript interface featuring responsive ticket overview cards, status filtering, category badges, and priority styling.
   - Built administrative user management panel, ticket creation modal, and ticket audit trail inspection modal.
   - Implemented client-side XSS sanitization via `escapeHtml()`.
3. **Authentication & RBAC Security (`app/security.py`, `app/main.py`)**:
   - Replaced plain passwords with PBKDF2-SHA256 password hashing.
   - Implemented legacy plaintext password auto-upgrade on successful login.
   - Built JWT token generation, signature validation, and claims extraction.
   - Enforced Role-Based Access Control: Regular users can only see and manage tickets they own; Admins and Support Engineers have organizational visibility.
4. **Automated CI/CD Pipeline (`.github/workflows/ci.yml`)**:
   - Authored GitHub Actions workflow triggered on push and pull request events to `main`.
   - Automated parallel test execution: Python unit tests (44 checks), Lambda operational validation (10 checks), and Terraform linting/validation.
5. **Security Hardening (PR #6 & PR #7)**:
   - Removed public HTTP ingress in security groups in favor of SSM port-forwarding.
   - Configured `force_destroy = false` on the S3 attachment bucket to prevent accidental bucket destruction.

---

### 3.2 Member 2: Layanya (`Layanya-29`)
**Primary Role:** Serverless & Event-Driven Operations Engineer  
**Commits Authored / Merged:** `8929535`, PR #1

#### Key Contributions & Deliverables:
1. **AWS Lambda Attachment Processor (`lambda/attachment_processor.py`)**:
   - Developed Python 3.12 Lambda handler processing asynchronous S3 `ObjectCreated:*` events.
   - Implemented robust S3 key URL-decoding supporting URL-encoded spaces (`+` and `%20`) and special characters (`%23`, `%26`).
   - Built prefix filtering ensuring objects outside `attachments/` or S3 folder markers (ending with `/`) are safely skipped.
2. **MIME Classification & Content Analysis**:
   - Developed file extension classifier categorizing uploads into Images (`.png`, `.jpg`, `.jpeg`), Documents (`.pdf`, `.docx`), and Logs (`.txt`, `.log`).
   - Integrated object metadata extraction (bucket name, object key, file size in bytes, event timestamp).
3. **Structured JSON Logging & CloudWatch Monitoring**:
   - Engineered machine-readable JSON logging format containing UTC timestamps, event type (`ATTACHMENT_PROCESSED_SUCCESSFULLY`), request ID, bucket, key, file size, and classification.
   - Built batch isolation error handling: failure on a single malformed event payload does not abort the processing of other records in the batch.
4. **Operational Testing & Runbook (`scripts/validate_lambda_operations.py`, `docs/lambda-operations-runbook.md`)**:
   - Authored standalone offline validation script testing all 10 Lambda operational requirements with zero cloud dependencies.
   - Created comprehensive operations manual covering Lambda deployment, log stream monitoring, and metric alarm thresholds.

---

### 3.3 Member 3: Vasanthasither / VK (`vasu0810` / `VK`)
**Primary Role:** Cloud Infrastructure & Production Deployment Lead (DevOps / Infrastructure Engineer)  
**Commits Authored / Merged:** `3d45290`, `4287c7d`, `7f7d418`, `f1f5158`, `93c058a`, `e415f1d`, `a43d7a7`, `0108f23`, `7055eb4`, `8366e15`, `c105e66`, `e8a1f37`, `554ecb0`, `c9b4fc4`, `9aad092`

#### Key Contributions & Deliverables:
1. **Modular Infrastructure as Code (`terraform/`)**:
   - **VPC & Networking (`vpc.tf`, `security_groups.tf`)**: Custom VPC `10.0.0.0/16`, public subnet `10.0.1.0/24`, private database subnets `10.0.2.0/24` and `10.0.3.0/24`, internet gateway, and security group chaining.
   - **Storage & Identity (`s3.tf`, `iam.tf`)**: Private attachment bucket with AES-256 encryption, public access block, IAM instance profile, and scoped S3 read/write policies.
   - **Database (`rds.tf`)**: Amazon RDS PostgreSQL 15.19 instance in private subnets with KMS storage encryption and deletion protection.
   - **Compute Host (`ec2.tf`, `outputs.tf`)**: Amazon Linux 2023 `t3.micro` instance with encrypted EBS root volume and machine-readable output exports.
2. **Production Deployment Engineering (`deploy/`, `docs/`)**:
   - **Systemd Service (`ticketdesk.service`)**: Non-root execution (`ticketdesk:ticketdesk`), automatic restart, and process sandboxing (`ProtectHome=true`, `ProtectSystem=full`, `PrivateTmp=true`).
   - **Reverse Proxy (`nginx-ticketdesk.conf`)**: Port 80 proxying to Uvicorn port 8000, 15 MB upload limits, buffering, and security response headers.
   - **Automation (`install.sh`, `rollback.sh`)**: Idempotent deployment installer and automated rollback script creating timestamped backups (`/opt/ticketdesk.bak.<timestamp>`).
   - **Runbook (`docs/ec2-deployment-runbook.md`)**: Authored 272-line production deployment manual.
3. **S3 Attachment Download CORS Remediation (PR #8)**:
   - Diagnosed browser `Download error: Failed to fetch` root cause (browser CORS restriction on S3 redirects).
   - Engineered dual-mode frontend download in `app/static/index.html` querying `?redirect=false` and triggering native anchor downloads.
   - Updated `app/storage.py` to inject `ResponseContentDisposition` with RFC 6266 / RFC 5987 UTF-8 filename sanitization.
   - Updated storage test suite in `tests/test_attachment_prefix.py`.
4. **Release Management & Integration Auditing**:
   - Performed strict read-only security audits and executed pull request merges for PR #1, PR #2, PR #3, PR #4, and PR #8 into `main`.

---

### 3.4 Shared Responsibility Matrix

| Project Layer / Task | Primary Owner | Secondary Reviewer | Verifiable Repository Artifact |
| :--- | :--- | :--- | :--- |
| **VPC, Subnets & Routing** | Vasanthasither (`VK`) | Aijay | `terraform/vpc.tf`, `terraform/security_groups.tf` |
| **S3 Storage & EC2 IAM** | Vasanthasither (`VK`) | Aijay | `terraform/s3.tf`, `terraform/iam.tf` |
| **RDS PostgreSQL Setup** | Vasanthasither (`VK`) | Aijay | `terraform/rds.tf` |
| **EC2 Instance Provisioning** | Vasanthasither (`VK`) | Aijay | `terraform/ec2.tf`, `terraform/outputs.tf` |
| **FastAPI REST API & Models** | Aijay | Vasanthasither (`VK`) | `app/main.py`, `app/models.py`, `app/database.py` |
| **Single-Page UI Frontend** | Aijay | Vasanthasither (`VK`) | `app/static/index.html` |
| **Authentication & RBAC** | Aijay | Vasanthasither (`VK`) | `app/security.py`, `tests/test_security_auth.py` |
| **Lambda Attachment Processor**| Layanya | Vasanthasither (`VK`) | `lambda/attachment_processor.py`, `tests/test_lambda.py` |
| **Lambda Operational Test Run**| Layanya | Vasanthasither (`VK`) | `scripts/validate_lambda_operations.py` |
| **Nginx Proxy & Systemd Unit**| Vasanthasither (`VK`) | Aijay | `deploy/nginx-ticketdesk.conf`, `deploy/ticketdesk.service` |
| **Install & Rollback Scripts** | Vasanthasither (`VK`) | Aijay | `deploy/install.sh`, `deploy/rollback.sh` |
| **S3 Attachment Download Fix** | Vasanthasither (`VK`) | Aijay | `app/static/index.html`, `app/storage.py`, PR #8 |
| **CI/CD Workflow Automation** | Aijay | Vasanthasither (`VK`) | `.github/workflows/ci.yml` |
| **Release Management & Merges**| Vasanthasither (`VK`) | Aijay | Merges of PR #1, #2, #3, #4, #8 |

---

## 4. AWS Cloud Services Technical Deep-Dive

### 4.1 Amazon VPC (Virtual Private Cloud)
- **VPC ID**: `vpc-0f94f37ed0d7f21c`
- **CIDR**: `10.0.0.0/16` (65,536 private IPv4 addresses).
- **DNS Attributes**: `enable_dns_hostnames = true` and `enable_dns_support = true`.
- **Subnet Layout**:
  - `public-subnet-1` (`10.0.1.0/24`): Hosted in `ap-south-1a`. Associated with an Internet Gateway route (`0.0.0.0/0 -> igw`).
  - `private-subnet-1` (`10.0.2.0/24`): Hosted in `ap-south-1a`. No internet route.
  - `private-subnet-2` (`10.0.3.0/24`): Hosted in `ap-south-1b`. No internet route.

### 4.2 Amazon EC2 (Elastic Compute Cloud)
- **Instance ID**: `i-06b006e5c734c07b2`
- **Instance Type**: `t3.micro` (2 vCPUs, 1.0 GiB RAM).
- **Operating System**: Amazon Linux 2023 (AL2023, x86_64).
- **Network Interface**: Public IP `3.6.91.98`, Private IP `10.0.1.180`.
- **Root Volume**: 20 GiB General Purpose SSD (`gp3`), encrypted with AWS-managed EBS key.

### 4.3 Amazon RDS (Relational Database Service) PostgreSQL
- **Instance Identifier**: `ticketdesk-poc-db`
- **Engine Version**: PostgreSQL 15.19.
- **Instance Class**: `db.t3.micro`.
- **Private Endpoint**: `ticketdesk-poc-db.c9kqoyg48t3n.ap-south-1.rds.amazonaws.com:5432`.
- **Subnet Group**: `ticketdesk-poc-db-subnet-group` spanning `10.0.2.0/24` and `10.0.3.0/24`.
- **Data Safety**: Storage encryption enabled (`storage_encrypted = true`), deletion protection enabled (`deletion_protection = true`).

### 4.4 Amazon S3 (Simple Storage Service)
- **Bucket Name**: `ticketdesk-poc-attachments-20261121110030237200000001`
- **Public Access**: Blocked across all 4 parameters (`block_public_acls`, `block_public_policy`, `ignore_public_acls`, `restrict_public_buckets`).
- **Encryption**: Server-Side Encryption with Amazon S3 managed keys (`AES256`).
- **Lifecycle & Safety**: Object versioning enabled; `force_destroy = false` configured in `terraform/s3.tf`.

### 4.5 AWS Lambda (Serverless Compute)
- **Function Name**: `ticketdesk-poc-attachment-processor`
- **Runtime**: Python 3.12 (architecture `x86_64`).
- **Trigger**: Amazon S3 `s3:ObjectCreated:*` event filter restricted to prefix `attachments/`.
- **Memory & Timeout**: 128 MB memory limit, 30-second execution timeout.

### 4.6 AWS Systems Manager (SSM) Session Manager
- **Mechanism**: Outbound-only agent connection (`amazon-ssm-agent`).
- **Function**: Enables secure administrative shell access and TCP port forwarding (`AWS-StartPortForwardingSession`) without exposing SSH (port 22) or web traffic (port 80) to the open internet.

---

> [!NOTE]
> ### [IMAGE PLACEHOLDER 2: AWS Management Console Resources]
> **Suggested Screenshot:** Split screen or collage showing (1) EC2 Instances view with instance `i-06b006e5c734c07b2` running, (2) RDS Databases view with `ticketdesk-poc-db` available, and (3) S3 Buckets view with public access blocked.  
> **Dimensions:** Full Width, Centered.

---

## 5. Application Architecture & Data Layer

### 5.1 Backend Service Framework (FastAPI)
The backend service utilizes FastAPI, capitalizing on asynchronous request processing and Pydantic data schemas:
- **`app/main.py`**: Declares endpoints for authentication (`/api/login`, `/api/register`), ticket lifecycle (`/api/tickets`, `/api/tickets/{id}/status`), user management (`/api/users`), and attachments (`/api/tickets/{id}/attachment`).
- **`app/models.py`**: Defines relational models:
  - `User`: Handles username, role (`Admin`, `Support Engineer`, `User`), and PBKDF2-hashed password.
  - `Ticket`: Tracks title, description, category (`Hardware`, `Software`, `Network`, `Access`), priority (`Low`, `Medium`, `High`, `Critical`), status (`Open`, `In Progress`, `Resolved`, `Closed`), assigned engineer, and attachment reference.
  - `AuditLog`: Maintains immutable timestamped records of every ticket transition and actor.

### 5.2 Database Connectivity & Connection Pooling
- **`app/database.py`**: Configures SQLAlchemy engine connecting to Amazon RDS:
  ```python
  engine = create_engine(
      DATABASE_URL,
      pool_pre_ping=True,
      pool_recycle=300,
      connect_args={"sslmode": "require"}
  )
  ```
- **`pool_pre_ping=True`**: Tests connections before vending them from the pool, preventing stale connection exceptions.
- **`sslmode=require`**: Enforces end-to-end TLS encryption between EC2 and RDS.

---

> [!NOTE]
> ### [IMAGE PLACEHOLDER 3: TicketDesk Application Web Interface]
> **Suggested Screenshot:** Browser window showing `http://localhost:8081` with the ticket dashboard, summary statistics cards, ticket table, and active user profile.  
> **Dimensions:** Full Width, Centered.

---

## 6. Serverless Operations & Event-Driven Processing

### 6.1 Event Flow & Key Decoding
When an attachment is uploaded through the application:
1. FastAPI streams the file to S3 under key `attachments/<UUID>_<filename>`.
2. Amazon S3 emits an `ObjectCreated:Put` event delivering an event JSON payload to Lambda.
3. The Lambda handler parses the record:
   ```python
   raw_key = record["s3"]["object"]["key"]
   object_key = urllib.parse.unquote_plus(raw_key)
   ```
4. S3 URL-decodes spaces and special characters (e.g. `test+file%20name.png` -> `test file name.png`).

### 6.2 Structured CloudWatch JSON Logging
The Lambda function emits structured JSON events directly to CloudWatch Logs:
```json
{
  "timestamp": "2026-11-23T08:40:49.165829Z",
  "level": "INFO",
  "event_type": "ATTACHMENT_PROCESSED_SUCCESSFULLY",
  "service": "ticketdesk-attachment-processor",
  "request_id": "c834b522-270e-476c-9f63-01e85e4181ae",
  "bucket": "ticketdesk-poc-attachments-20261121110030237200000001",
  "key": "attachments/3f2b8a91c0e4_Windows_Print_Error_Dialog.png",
  "file_type": "image",
  "size_bytes": 1048576
}
```

---

> [!NOTE]
> ### [IMAGE PLACEHOLDER 4: CloudWatch Logs Stream]
> **Suggested Screenshot:** CloudWatch Management Console showing log group `/aws/lambda/ticketdesk-poc-attachment-processor` with structured JSON entries confirming successful attachment processing.  
> **Dimensions:** Full Width, Centered.

---

## 7. Comprehensive Security Architecture

### 7.1 Defense-in-Depth Model
```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       Multi-Layer Security Model                            │
├───────────────────┬─────────────────────────────────────────────────────────┤
│ Layer 1: Edge     │ Zero Inbound Ports; AWS SSM Agent Tunneling             │
├───────────────────┼─────────────────────────────────────────────────────────┤
│ Layer 2: Network  │ Private RDS Subnets; Security Group Chaining (5432)     │
├───────────────────┼─────────────────────────────────────────────────────────┤
│ Layer 3: Host     │ Non-root user 'ticketdesk'; systemd ProtectHome=true    │
├───────────────────┼─────────────────────────────────────────────────────────┤
│ Layer 4: Web      │ Nginx Reverse Proxy; X-Frame-Options; 15 MB body limit  │
├───────────────────┼─────────────────────────────────────────────────────────┤
│ Layer 5: App/Data │ PBKDF2 Password Hash; JWT Tokens; S3 900s Presigned URLs│
└───────────────────┴─────────────────────────────────────────────────────────┘
```

### 7.2 Detailed Security Controls
1. **Network Security**:
   - `ec2_sg` (`sg-06863b61eed03be55`): All public inbound traffic disabled. Administrative access achieved exclusively via AWS SSM Session Manager.
   - `rds_sg` (`sg-0003472b619f5f4f5`): Inbound port 5432 strictly restricted to source `ec2_sg.id`.
2. **Identity & Credential Protection**:
   - Zero hardcoded passwords or API keys in Git.
   - Host configuration stored in `/opt/ticketdesk/app/.env` with permissions `600` (`chmod 600`), owned by `ticketdesk:ticketdesk`.
3. **Data Encryption**:
   - At Rest: S3 AES-256 Server-Side Encryption; RDS AWS-KMS volume encryption; EC2 EBS volume encryption.
   - In Transit: PostgreSQL connection enforces `sslmode=require`; S3 presigned URLs operate exclusively over TLS/HTTPS.
4. **Application Hardening**:
   - Password hashing: PBKDF2 with SHA-256 (100,000 iterations).
   - Filename sanitization: `_attachment_content_disposition()` strips CRLF (`\r`, `\n`) to eliminate HTTP Response Splitting, and uses `os.path.basename()` to eliminate Path Traversal attacks.

---

## 8. End-to-End Implementation Procedure

The POC was implemented across 8 sequential engineering phases:

- **Phase 1: Foundation & Version Control**
  - Git repository setup, `.gitignore` configuration, directory structure layout.
- **Phase 2: Core Application & Data Architecture**
  - FastAPI application endpoints, SQLAlchemy database models, user authentication, and frontend SPA interface.
- **Phase 3: Serverless Operations & Monitoring**
  - Python Lambda attachment processor, S3 event triggers, CloudWatch structured JSON logging, and offline test suite.
- **Phase 4: Cloud Infrastructure as Code (Terraform)**
  - Amazon VPC, public/private subnets, Internet Gateway, RDS PostgreSQL, S3 bucket storage, and IAM instance profiles.
- **Phase 5: Application Security Hardening**
  - PBKDF2 password hashing migration, JWT token validation, Role-Based Access Control, and XSS sanitization.
- **Phase 6: Production Deployment Engineering**
  - Systemd service configuration, Nginx reverse proxy, automated installer (`install.sh`), rollback script (`rollback.sh`), and operational runbook.
- **Phase 7: Cloud Attachment Download CORS Remediation (PR #8)**
  - Dual-mode frontend download (`redirect=false`), S3 presigned URL Content-Disposition injection, and storage unit tests.
- **Phase 8: Runtime Deployment Synchronization & Verification**
  - EC2 deployment directory synchronization to `/opt/ticketdesk`, service restart, and live browser validation via SSM port forwarding.

---

## 9. Automated CI/CD Pipeline & Quality Assurance

### 9.1 GitHub Actions Workflow (`.github/workflows/ci.yml`)
The continuous integration pipeline runs on every push and pull request targeting `main`:

```yaml
name: TicketDesk CI Pipeline

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

permissions:
  contents: read

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  python-ci:
    name: Python Test & Lambda Validation
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: "pip"
      - run: pip install -r app/requirements.txt
      - run: python -m unittest discover tests -v
      - run: python scripts/validate_lambda_operations.py

  terraform-ci:
    name: Terraform Format & Validation
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: terraform
    steps:
      - uses: actions/checkout@v4
      - uses: hashicorp/setup-terraform@v3
        with:
          terraform_version: "1.10.5"
      - run: terraform fmt -check -diff
      - run: terraform init -backend=false
      - run: terraform validate
```

---

> [!NOTE]
> ### [IMAGE PLACEHOLDER 5: GitHub Actions CI Pipeline Run]
> **Suggested Screenshot:** GitHub repository Actions tab showing the `TicketDesk CI Pipeline` run with green checkmarks for both `Python Test & Lambda Validation` and `Terraform Format & Validation`.  
> **Dimensions:** Full Width, Centered.

---

## 10. Test Execution & Verification Evidence

### 10.1 Unit & Integration Test Suite (44 Tests Passed)
The automated test suite covers all application and storage components:
```
test_01_prefix_constant (test_attachment_prefix...) ....................... ok
test_02_format_s3_key_bare_filename (test_attachment_prefix...) ........... ok
test_03_format_s3_key_already_prefixed (test_attachment_prefix...) ........ ok
test_04_format_s3_key_leading_slashes (test_attachment_prefix...) ......... ok
test_05_s3_upload_stores_with_prefix (test_attachment_prefix...) .......... ok
test_06_lambda_notification_prefix_compatibility (...) .................... ok
test_07_s3_download_target_with_prefix (...) .............................. ok
test_08_s3_download_target_fallback_normalization (...) ................... ok
test_09_legacy_s3_uri_compatibility (...) ................................. ok
test_10_local_fallback_when_s3_unset (...) ................................ ok
test_11_legacy_local_attachment_intact (...) .............................. ok
test_12_disallowed_extension_rejected (...) ............................... ok
test_13_oversized_file_rejected (...) ..................................... ok
test_14_path_traversal_contained (...) .................................... ok
test_health_check_returns_200 (test_health...) ............................ ok
test_classify_file_type (test_lambda...) .................................. ok
test_empty_or_malformed_event_payload (test_lambda...) .................... ok
test_error_isolation_in_batch (test_lambda...) ............................ ok
test_folder_marker_skipped_safely (test_lambda...) ......................... ok
test_multi_record_batch_processing (test_lambda...) ....................... ok
test_non_attachment_prefix_skipped (test_lambda...) ....................... ok
test_optional_sns_notification_when_configured (test_lambda...) ........... ok
test_parse_s3_record_valid (test_lambda...) ............................... ok
test_single_valid_attachment_processed (test_lambda...) ................... ok
test_url_encoded_object_key_decoding (test_lambda...) ..................... ok
test_utc_timestamp_format (test_lambda...) ................................ ok
test_01_password_hashing_pbkdf2 (test_security_auth...) ................... ok
test_02_empty_password_rejection (test_security_auth...) .................. ok
test_03_legacy_plaintext_password_upgrade (...) ........................... ok
test_04_token_generation_and_verification (...) ........................... ok
test_05_tampered_token_rejection (...) .................................... ok
test_06_expired_token_rejection (...) ..................................... ok
test_07_login_success_returns_bearer_token (...) .......................... ok
test_08_login_invalid_credentials_rejected (...) .......................... ok
test_09_unauthenticated_request_rejected (...) ............................. ok
test_10_header_spoofing_blocked_by_default (...) .......................... ok
test_10b_header_auth_allowed_only_when_explicitly_configured (...) ........ ok
test_11_valid_bearer_token_authenticates (...) ............................ ok
test_12_user_listing_rbac (...) ........................................... ok
test_13_ticket_ownership_isolation (...) .................................. ok
test_14_attachment_download_rbac (...) .................................... ok
test_15_legacy_uploads_requires_auth_and_rbac (...) ....................... ok
test_16_postgresql_sslmode_enforced (...) ................................. ok
test_17_stored_xss_payload_persisted_safely_and_frontend_escaping_present . ok

----------------------------------------------------------------------
Ran 44 tests in 12.824s

OK
```

### 10.2 Lambda Operational Offline Verification (10 Checks Passed)
```
======================================================================
TicketDesk IT Support POC - Lambda Operational Validation (Phase 8)
======================================================================
Execution Mode: Local Sandbox (Zero AWS Credentials / Zero Network Calls)

[PASS] 1. Module Import: 'attachment_processor' imported successfully.
[PASS] 2. Event Parsing: All S3 metadata fields parsed accurately.
[PASS] 3. URL Decoding: Decoded '+' and '%20' into spaces and '%23' into '#'.
[PASS] 4. Prefix Filtering: Objects outside 'attachments/' are safely skipped.
[PASS] 5. Folder Markers: Directory placeholder 'attachments/' safely ignored.
[PASS] 6. Structured Logging: Emits machine-readable JSON log events.
[PASS] 7. UTC Timestamps: Formatted cleanly as ISO-8601.
[PASS] 8. Batch Isolation: Malformed record fails safely without aborting batch.
[PASS] 9. SNS Bypass: When SNS_TOPIC_ARN is empty, SNS calls are cleanly skipped.
[PASS] 10. Offline Verification: All checks completed with 0 cloud dependencies.

======================================================================
Validation Summary: 10/10 Operational Checks Passed
======================================================================
```

---

> [!NOTE]
> ### [IMAGE PLACEHOLDER 6: Test Suite Terminal Execution]
> **Suggested Screenshot:** Terminal screenshot showing the successful completion of `python -m unittest discover tests -v` (44 passed) and `python scripts/validate_lambda_operations.py` (10 passed).  
> **Dimensions:** Full Width, Centered.

---

## 11. Production Deployment, Service Hosting & Rollback Strategy

### 11.1 EC2 Host Directory Structure
```
/opt/ticketdesk/
├── app/
│   ├── .env                       <- Production environment variables (chmod 600)
│   ├── database.py                <- PostgreSQL engine configuration
│   ├── main.py                    <- FastAPI application endpoints
│   ├── models.py                  <- SQLAlchemy relational models
│   ├── requirements.txt           <- Application Python dependencies
│   ├── security.py                <- PBKDF2 hashing and JWT token handlers
│   ├── storage.py                 <- S3 presigned URL generation and upload logic
│   └── static/
│       └── index.html             <- Dynamic frontend SPA interface
├── deploy/
│   ├── install.sh                 <- Automated idempotent deployment script
│   ├── nginx-ticketdesk.conf      <- Production Nginx reverse proxy configuration
│   ├── rollback.sh                <- Automated snapshot restoration script
│   └── ticketdesk.service         <- Systemd sandboxed service unit
└── venv/                          <- Dedicated Python 3.11 virtual environment
```

### 11.2 Automated Deployment Script (`deploy/install.sh`)
The installer executes an 8-step sequence:
1. Validates root execution privileges.
2. Creates system user and group `ticketdesk`.
3. Creates directory hierarchy under `/opt/ticketdesk`.
4. Creates timestamped backup snapshot: `cp -r /opt/ticketdesk /opt/ticketdesk.bak.<timestamp>`.
5. Copies application and deployment code.
6. Installs and upgrades Python dependencies in `/opt/ticketdesk/venv`.
7. Sets ownership `ticketdesk:ticketdesk` and directory permissions `750`.
8. Configures Nginx reverse proxy, validates syntax (`nginx -t`), and restarts `ticketdesk.service`.

### 11.3 Automated Rollback Script (`deploy/rollback.sh`)
If a newly deployed version fails verification:
```bash
sudo bash /opt/ticketdesk/deploy/rollback.sh
```
1. Locates the latest backup snapshot (`/opt/ticketdesk.bak.<timestamp>`).
2. Stops `ticketdesk.service`.
3. Preserves the active production `/opt/ticketdesk/app/.env`.
4. Restores application files from the backup snapshot.
5. Re-applies permissions and restarts `ticketdesk.service` and Nginx.

---

> [!NOTE]
> ### [IMAGE PLACEHOLDER 7: Systemd Service Status & Nginx Health Check]
> **Suggested Screenshot:** Terminal screenshot showing `sudo systemctl status ticketdesk --no-pager` showing active running state with PID, followed by `curl -i http://127.0.0.1/health` returning HTTP 200.  
> **Dimensions:** Full Width, Centered.

---

## 12. Critical Technical Challenges & Engineering Solutions

### Challenge 1: S3 Attachment Download Browser CORS Failure
- **Symptom**: Clicking an attachment in the browser displayed `Download error: Failed to fetch`.
- **Root Cause**: The frontend called `fetch('/api/tickets/{id}/attachment')`. The backend returned an HTTP 307 redirect to the S3 presigned URL. The browser followed the redirect cross-origin, but because the private S3 bucket had no CORS headers, the browser's JavaScript sandbox blocked the response.
- **Solution (PR #8, commit `c9b4fc4`)**:
  1. Updated backend to support `?redirect=false`, returning JSON: `{"download_url": "...", "filename": "...", "expires_in": 900}`.
  2. Updated `app/storage.py` to sign the presigned URL with `ResponseContentDisposition` forcing direct file download.
  3. Updated `app/static/index.html` to create a native browser anchor (`<a>`) and trigger `.click()`. Native browser anchor downloads are top-level navigations not restricted by CORS.

### Challenge 2: EC2 Deployment Path Mismatch
- **Symptom**: After pulling PR #8 on EC2, the browser still threw `Failed to fetch`.
- **Root Cause**: On EC2, `git pull` was executed in `/home/ssm-user/project-ticketdesk`. However, `ticketdesk.service` runs out of `/opt/ticketdesk` and enforces `ProtectHome=true`, strictly isolating the process from `/home`.
- **Solution**:
  Synchronized updated files to the production directory:
  ```bash
  sudo cp /home/ssm-user/project-ticketdesk/app/static/index.html /opt/ticketdesk/app/static/index.html
  sudo cp /home/ssm-user/project-ticketdesk/app/storage.py /opt/ticketdesk/app/storage.py
  sudo chown -R ticketdesk:ticketdesk /opt/ticketdesk/app/
  sudo systemctl restart ticketdesk.service
  ```
  Cleared browser cache via hard refresh (`Ctrl + Shift + R`). The download succeeded immediately.

### Challenge 3: Missing HashiCorp Archive Provider Declaration
- **Symptom**: Terraform validation failed during serverless module integration.
- **Root Cause**: The `archive_file` data source required `hashicorp/archive`, but the provider was not declared in `terraform/providers.tf`.
- **Solution (commit `a43d7a7`)**: Added the explicit provider declaration to `terraform/providers.tf` and established an explicit `depends_on` relationship between the Lambda function and the CloudWatch log group.

---

> [!NOTE]
> ### [IMAGE PLACEHOLDER 8: Successful S3 Attachment Download in Browser]
> **Suggested Screenshot:** Browser window showing Ticket #3 details modal ("Printer error with attached screenshot") and the downloaded file `Windows_Print_Error_Dialog.png` in the browser download shelf/bar.  
> **Dimensions:** Full Width, Centered.

---

## 13. Complete Git Commit & Pull Request Release History

The project repository contains 31 commits across 8 merged Pull Requests:

| Commit SHA | Author | Branch / PR | Commit Message / Description |
| :--- | :--- | :--- | :--- |
| `93f8853` | AIJAY RAMANUJAM G | `main` | Initial commit |
| `1e6ceaa` | aijay | `main` | Initial repo setup with .gitignore and folder structure |
| `000b123` | aijay | `main` | Add complete dynamic TicketDesk app with RBAC, signup, and light theme |
| `3d45290` | VK | `feature/cloud-infrastructure` | Add Terraform networking and security foundation |
| `4287c7d` | VK | `feature/cloud-infrastructure` | feat(terraform): add S3 storage and EC2 IAM foundation |
| `7f7d418` | VK | `feature/cloud-infrastructure` | feat(terraform): add Phase 4 Amazon RDS PostgreSQL infrastructure |
| `db62bba` | aijay | `feature/application-integration` | feat(app): configure PostgreSQL-ready database connection |
| `1dce1c3` | aijay | `feature/application-integration` | feat(app): integrate secure local and S3 ticket attachments |
| `8929535` | Layanya-29 | `serverless-operations` | feat(lambda): implement attachment processing and monitoring |
| `f1f5158` | VK | `feature/cloud-infrastructure` | feat(terraform): add EC2 compute instance, outputs, and RDS storage encryption |
| `a68411d` | aijay | `feature/application-integration` | fix(app): align S3 attachment keys with Lambda prefix |
| `8779908` | aijay | `feature/application-integration` | fix(app): resolve SQLAlchemy typing and attachment integration diagnostics |
| `a61218c` | aijay | `feature/application-integration` | feat(app): implement security remediation for auth, password hashing, and rbac |
| `8366e15` | VK | `feature/application-integration` | fix(app): remediate security audit findings |
| `c105e66` | vasu0810 | `main` | Merge pull request #3 from AIJAY-G/feature/application-integration |
| `93c058a` | VK | `feature/cloud-infrastructure` | fix(terraform): harden app ingress and RDS deletion safety |
| `e415f1d` | vasu0810 | `main` | Merge pull request #2 from AIJAY-G/feature/cloud-infrastructure |
| `0108f23` | VK | `serverless-operations` | Merge origin/main into serverless-operations |
| `a43d7a7` | VK | `serverless-operations` | fix(terraform): declare archive provider and establish Lambda log group dependency |
| `7055eb4` | vasu0810 | `main` | Merge pull request #1 from AIJAY-G/serverless-operations |
| `e8a1f37` | VK | `feature/ec2-deployment` | feat(deploy): add reproducible EC2 deployment, systemd, Nginx, runbook (+635 lines) |
| `554ecb0` | vasu0810 | `main` | Merge pull request #4 from AIJAY-G/feature/ec2-deployment |
| `fdbc7ff` | aijay | `feature/github-actions-cicd` | ci(github-actions): implement automated tests, lambda validation, and terraform checks |
| `53d4126` | AIJAY RAMANUJAM G | `main` | Merge pull request #5 from AIJAY-G/feature/github-actions-cicd |
| `c38d687` | aijay | `feature/ssm-only-access` | feat(security): remove public HTTP ingress and implement SSM-only access |
| `5954628` | AIJAY RAMANUJAM G | `main` | Merge pull request #6 from AIJAY-G/feature/ssm-only-access |
| `b33bcdb` | aijay | `feature/s3-force-destroy-safety` | fix(terraform): set s3 attachment bucket force_destroy to false for data safety |
| `457f57d` | AIJAY RAMANUJAM G | `main` | Merge pull request #7 from AIJAY-G/feature/s3-force-destroy-safety |
| `0884b30` | VK | `fix/s3-attachment-download` | Agent host session baseline checkpoint |
| `c9b4fc4` | VK | `fix/s3-attachment-download` | Fix S3 attachment downloads |
| `9aad092` | vasu0810 | `main` | Merge pull request #8 from AIJAY-G/fix/s3-attachment-download |

---

## 14. Evaluator Technical Viva & Interview Preparation (20 Questions & Answers)

### Question 1: What is the primary architecture of the TicketDesk POC?
> **Answer**: TicketDesk is a multi-tier cloud application hosted on AWS. It uses an Amazon EC2 instance running Amazon Linux 2023 for compute, Nginx as a reverse proxy, and FastAPI with Uvicorn for application logic. Relational data is stored in a private Amazon RDS PostgreSQL database, file attachments are stored in an encrypted Amazon S3 bucket, and file processing is handled serverlessly by an AWS Lambda function triggered by S3 events.

### Question 2: Why are database instances placed in private subnets?
> **Answer**: Amazon RDS instances are placed in private subnets with no default route to an Internet Gateway. This completely eliminates public internet exposure, preventing unauthorized port scans, automated credential stuffing, and external DDoS attacks against the database port (5432).

### Question 3: How is administrative access secured if EC2 has zero inbound rules?
> **Answer**: EC2 access is managed through AWS Systems Manager (SSM) Session Manager. The EC2 instance runs `amazon-ssm-agent`, which maintains an outbound TLS tunnel to the AWS SSM control plane. Operators forward port 80 to `localhost:8081` using the AWS CLI without opening port 22 (SSH) or port 80 to the public internet.

### Question 4: How does the application prevent CORS errors during S3 attachment downloads?
> **Answer**: When downloading S3 attachments, the frontend calls the backend with `?redirect=false`. The backend generates an S3 presigned URL with `ResponseContentDisposition` and returns it as a JSON payload. The frontend dynamically creates an off-screen `<a>` anchor element pointing to the URL and programmatically clicks it. Because native anchor downloads are top-level browser requests, they bypass the Cross-Origin Resource Sharing (CORS) restrictions enforced on programmatic JavaScript `fetch()` calls.

### Question 5: Why is `ResponseContentDisposition` required in the S3 presigned URL?
> **Answer**: By default, S3 returns files using their inline MIME type, causing browsers to render images and PDFs inside the active tab. Adding `ResponseContentDisposition` instructs AWS S3 to inject the `Content-Disposition: attachment; filename="..."` HTTP header, prompting the browser to trigger a file download dialog with the original clean filename.

### Question 6: What security sandboxing is implemented in `ticketdesk.service`?
> **Answer**: The systemd service enforces:
> - `User=ticketdesk` (non-root execution).
> - `ProtectHome=true` (makes `/home` completely inaccessible).
> - `ProtectSystem=full` (mounts `/usr`, `/boot`, and `/etc` as read-only).
> - `PrivateTmp=true` (allocates an isolated temporary directory).
> - `NoNewPrivileges=true` (prevents privilege escalation).

### Question 7: Why is Nginx used in front of Uvicorn?
> **Answer**: Nginx acts as a production-grade reverse proxy. It buffers slow client requests, enforces request body size limits (`client_max_body_size 15M`), injects standard security response headers (`X-Frame-Options`, `X-Content-Type-Options`), and provides a clean separation of concerns for static caching and future TLS termination.

### Question 8: How does the Lambda attachment processor handle URL-encoded filenames?
> **Answer**: S3 event records deliver object keys URL-encoded (e.g. spaces as `+` or `%20`). The Lambda function uses `urllib.parse.unquote_plus(raw_key)` to decode the key into standard UTF-8 text before logging and processing.

### Question 9: What is the purpose of batch error isolation in Lambda?
> **Answer**: When S3 delivers multiple event records in a single invocation batch, a failure in processing one record (e.g., malformed payload or missing key) is caught in an isolated `try-except` block. The error is logged to CloudWatch, and the loop proceeds to process the remaining records, preventing total batch failure.

### Question 10: How does password hashing work in the application?
> **Answer**: Passwords are saved as cryptographic hashes using PBKDF2 with SHA-256 and a random salt (100,000 iterations). During authentication, the stored hash is verified using constant-time comparison to prevent timing attacks. Plaintext passwords from initial seed data are automatically upgraded to PBKDF2 hashes upon first successful login.

### Question 11: How does the application enforce Role-Based Access Control (RBAC)?
> **Answer**: In `app/main.py`, endpoints verify `current_user.role`. For ticket downloads and viewing, users with the `User` role can only access tickets where `ticket.created_by == current_user.username`. Users with `Admin` or `Support Engineer` roles have permission to view and manage all tickets.

### Question 12: How is the database connection secured?
> **Answer**: In `app/database.py`, SQLAlchemy connects to RDS over private port 5432 with `sslmode=require` appended to the connection string, ensuring that all queries and datasets are encrypted in transit across the VPC.

### Question 13: What does the automated rollback script do?
> **Answer**: `deploy/rollback.sh` locates the most recent backup snapshot created during deployment (`/opt/ticketdesk.bak.<timestamp>`), stops the active service, preserves the active `/opt/ticketdesk/app/.env` file, restores the backup codebase, re-applies file ownership, and restarts `ticketdesk.service` and Nginx in under 10 seconds.

### Question 14: What prevents directory traversal attacks on uploaded files?
> **Answer**: In `app/storage.py`, filenames are processed through `os.path.basename()` to strip relative directory prefixes (`../../`). Furthermore, local paths are validated using Python's `Path.is_relative_to()` to ensure files can only be saved within the designated uploads directory.

### Question 15: Why is S3 bucket `force_destroy` set to `false`?
> **Answer**: Setting `force_destroy = false` prevents Terraform from destroying an S3 bucket that contains objects. This is an enterprise data protection safeguard against accidental data loss during infrastructure updates or state synchronization.

### Question 16: What happens if an uploaded file exceeds 10 MB?
> **Answer**: The application checks file size during the multipart stream read in `app/storage.py`. If the byte count exceeds 10 MB (`10 * 1024 * 1024`), the upload is immediately aborted, the temporary file is removed, and an HTTP 400 Bad Request error is returned.

### Question 17: How is the EC2 instance authenticated to AWS services?
> **Answer**: The EC2 instance uses an attached AWS IAM Instance Profile (`ticketdesk-poc-ec2-instance-profile`). Applications running on the host obtain short-lived AWS security credentials dynamically through the instance metadata service (IMDSv2), eliminating the need for hardcoded AWS access keys.

### Question 18: What CI/CD checks run before merging code to `main`?
> **Answer**: The GitHub Actions pipeline runs two parallel jobs:
> 1. `python-ci`: Executes 44 Python unit tests and 10 Lambda operational validation checks.
> 2. `terraform-ci`: Runs `terraform fmt -check` and `terraform validate`.

### Question 19: Why was there a deployment mismatch between `/home/ssm-user/` and `/opt/ticketdesk/`?
> **Answer**: On EC2, `git pull` was executed inside the operator's home directory (`/home/ssm-user/project-ticketdesk`). However, the systemd service was installed to run from `/opt/ticketdesk` and enforced `ProtectHome=true`. As a result, pulling code in `/home` did not affect `/opt/ticketdesk`. Synchronizing the files to `/opt/ticketdesk` and restarting the service resolved the issue.

### Question 20: How does the application prevent XSS attacks?
> **Answer**: The frontend implements `escapeHtml()` to sanitize all dynamic user strings (such as ticket titles, descriptions, and user names) before injecting them into the DOM, converting characters like `<`, `>`, `&`, `"`, and `'` into safe HTML character entities.

---

## 15. Visual Evidence & Screenshot Placement Checklist

Use this checklist to ensure all visual evidence items are inserted into their designated placeholders:

- [ ] **Placeholder 1 (Architecture)**: Exported architecture diagram inserted in Section 2.
- [ ] **Placeholder 2 (AWS Console)**: Screenshot of EC2, RDS, and S3 status inserted in Section 4.
- [ ] **Placeholder 3 (Web UI)**: Screenshot of the active TicketDesk dashboard inserted in Section 5.
- [ ] **Placeholder 4 (CloudWatch)**: Screenshot of structured JSON logs inserted in Section 6.
- [ ] **Placeholder 5 (GitHub Actions)**: Screenshot of green CI/CD pipeline run inserted in Section 9.
- [ ] **Placeholder 6 (Test Execution)**: Screenshot of terminal test pass (44/44) inserted in Section 10.
- [ ] **Placeholder 7 (Systemd & Nginx)**: Screenshot of active service and curl health check inserted in Section 11.
- [ ] **Placeholder 8 (Download Proof)**: Screenshot of successful S3 attachment download inserted in Section 12.

---

## 16. Project Limitations & Production Roadmap

### 16.1 Current POC Limitations
1. **Single Compute Host**: The application runs on a standalone EC2 instance without an Application Load Balancer (ALB) or Auto Scaling Group (ASG).
2. **SSM Port-Forwarding Access**: User access is achieved through SSM tunnels rather than public HTTPS with a custom Route 53 domain and ACM TLS certificate.
3. **Manual Host Deployment**: While CI/CD runs automated tests, deploying code to EC2 requires manual file synchronization from the local git repository.

### 16.2 Production Roadmap
1. **Multi-AZ Compute**: Migrate the EC2 instance into private subnets behind an internet-facing Application Load Balancer spanning multiple Availability Zones with an Auto Scaling Group.
2. **Automated CD Pipeline**: Implement AWS CodeDeploy or GitHub Actions self-hosted runners to automatically deploy tagged releases to EC2.
3. **Secrets Management**: Transition database passwords and JWT signing keys from `.env` files into AWS Secrets Manager with automatic credential rotation.
4. **CloudWatch Metrics & Alarms**: Implement custom CloudWatch metric filters and alarms for HTTP 5xx error rates, Lambda execution errors, and database connection pool saturation.

---
*Comprehensive technical documentation compiled and verified for the Virtusa Cloud Incubator Evaluation.*

