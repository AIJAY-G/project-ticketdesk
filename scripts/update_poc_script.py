# -*- coding: utf-8 -*-
"""
Script to inject Individual Contribution Deep-Dive, Step-by-Step Implementation,
Troubleshooting Reference, and Evaluator Technical Q&A into build_full_poc_word.py.
"""
import os

sec5_injection = '''    # --------------------------------------------------------------------------
    # 5.3 INDIVIDUAL CONTRIBUTION DEEP-DIVE: VASANTHA KUMARI S (vasu0810 / VK)
    # --------------------------------------------------------------------------
    add_h2(doc, "5.3 Individual Contribution Deep-Dive: Vasantha Kumari S (vasu0810 / VK)")
    add_p(doc, "Engineer Name: Vasantha Kumari S | GitHub Handle: vasu0810 / VK | Role: Cloud Infrastructure Architect, EC2 Deployment Lead & DevOps Engineer", bold_prefix="Engineer Profile: ")
    add_p(doc, "I was individually responsible for designing, provisioning, and hardening the foundational AWS cloud infrastructure using modular Terraform IaC, engineering the production EC2 application deployment environment (Nginx reverse proxy, systemd sandbox, deployment and rollback automation), resolving the critical cross-origin S3 attachment download defect (PR #8), and serving as the primary release gatekeeper merging verified pull requests into main.", bold_prefix="Core Mission: ")

    add_h3(doc, "5.3.1 Personal Objectives & Individual Scope of Work")
    add_bullet(doc, "Architect and implement reproducible, modular Terraform infrastructure across networking (VPC, public and private subnets, internet gateway, route tables), compute (EC2 instance, AmazonSSMManagedInstanceCore IAM profile), relational database (Amazon RDS PostgreSQL in isolated private subnets with storage encryption), and cloud object storage (Amazon S3 bucket with public access block and versioning).", "Infrastructure as Code (IaC): ")
    add_bullet(doc, "Build a production-grade host runtime on Amazon Linux 2023 with dedicated non-root service account (ticketdesk), sandboxed systemd service unit (ticketdesk.service with ProtectHome=true and NoNewPrivileges=true), Nginx reverse proxy routing port 80 to 127.0.0.1:8000, and automated install.sh and rollback.sh scripts.", "Production EC2 Deployment: ")
    add_bullet(doc, "Enforce zero-trust network ingress: close public HTTP (port 80) and SSH (port 22) security group rules entirely; enable administrative access and UI interaction exclusively via AWS Systems Manager (SSM) Session Manager encrypted port-forwarding (8081:80).", "Security Hardening: ")
    add_bullet(doc, "Troubleshoot, diagnose, and remediate the critical S3 attachment download failure caused by browser JavaScript CORS blocking on HTTP 307 redirects, modifying app/storage.py, app/static/index.html, and verifying test suites.", "Cross-Tier Defect Remediation: ")
    add_bullet(doc, "Review team pull requests, validate deployment dependencies, coordinate merge sequences across feature branches, and verify the 44-test Python and 10-check Lambda test suites before production signoff.", "Release Management: ")

    add_h3(doc, "5.3.2 Step-by-Step Implementation Procedure")
    add_bullet(doc, "Authored terraform/vpc.tf declaring regional CIDR 10.0.0.0/16, one public subnet (10.0.1.0/24) in ap-south-1a with Internet Gateway route, and two private database subnets (10.0.2.0/24 in ap-south-1a and 10.0.3.0/24 in ap-south-1b) forming an aws_db_subnet_group.", "Step 1 - VPC & Network Isolation: ")
    add_bullet(doc, "Authored terraform/rds.tf declaring an aws_db_instance running PostgreSQL 15.19 on db.t3.micro, 20GB gp3 storage, storage_encrypted = true, deletion_protection = true, placed strictly inside the private DB subnet group with security group allowing ingress on port 5432 exclusively from the EC2 security group.", "Step 2 - Encrypted RDS PostgreSQL: ")
    add_bullet(doc, "Authored terraform/s3.tf creating an Amazon S3 bucket with aws_s3_bucket_public_access_block (all 4 public block flags set to true), AES-256 server-side encryption, versioning enabled, and force_destroy = false for production data safety.", "Step 3 - Private S3 Object Storage: ")
    add_bullet(doc, "Authored terraform/iam.tf configuring an EC2 IAM instance profile attached with AmazonSSMManagedInstanceCore for keyless SSM access and a least-privilege inline S3 policy granting PutObject, GetObject, and DeleteObject scoped to the attachment bucket.", "Step 4 - Least-Privilege IAM & SSM: ")
    add_bullet(doc, "Authored terraform/ec2.tf launching an Amazon Linux 2023 t3.micro instance in public subnet 1 with the IAM instance profile and zero inbound security group rules.", "Step 5 - Hardened EC2 Compute Host: ")
    add_bullet(doc, "Authored deploy/ticketdesk.service, deploy/nginx-ticketdesk.conf, deploy/install.sh, deploy/rollback.sh, and deploy/.env.production.template (+635 lines in commit e8a1f37, PR #4). Installed Uvicorn behind Nginx at /opt/ticketdesk.", "Step 6 - EC2 Service & Proxy Engineering: ")
    add_bullet(doc, "Diagnosed browser CORS blocking on presigned S3 downloads. Added ?redirect=false endpoint mode in app/storage.py, implemented native <a> anchor fallback in app/static/index.html, added unit tests in tests/test_attachment_prefix.py, and deployed to /opt/ticketdesk (PR #8, commit c9b4fc4).", "Step 7 - S3 CORS Remediation (PR #8): ")
    add_bullet(doc, "Executed 44 unit tests (OK) and 10 Lambda checks (10/10 PASS), verified systemctl status ticketdesk (active running), validated Nginx proxy response (HTTP 200 OK), and confirmed SSM port-forwarding access at http://localhost:8081.", "Step 8 - End-to-End Operational Verification: ")

    add_h3(doc, "5.3.3 Individual Contribution Mapping Matrix")
    ind_headers = ["Infrastructure / Component", "What I Implemented", "What I Configured", "What I Tested & Verified"]
    ind_rows = [
        ["Amazon VPC & Subnets", "CIDR 10.0.0.0/16, Public Subnet (10.0.1.0/24), 2 Private Subnets (10.0.2.0/24, 10.0.3.0/24), IGW & route tables in terraform/vpc.tf.", "DNS hostnames enabled, subnet route associations, public IP auto-assign on public subnet.", "Terraform apply clean run; VPC console state available; route table isolation verified."],
        ["Amazon RDS PostgreSQL", "aws_db_instance 'ticketdesk-poc-db', engine postgres 15.19, db.t3.micro, 20GB gp3 storage in terraform/rds.tf.", "storage_encrypted = true, deletion_protection = true, db_subnet_group_name, security group ingress port 5432.", "RDS console state 'Available'; psql connectivity from EC2 over private IP with sslmode=require."],
        ["Amazon S3 Bucket", "aws_s3_bucket, public access block (all 4 flags true), AES-256 SSE encryption in terraform/s3.tf.", "Versioning enabled, force_destroy = false, S3 bucket notification linking uploads to Lambda.", "Uploaded attachments stored under attachments/ prefix; confirmed private via S3 console."],
        ["IAM & Access Security", "EC2 IAM Role, Instance Profile, least-privilege inline S3 policy in terraform/iam.tf.", "AmazonSSMManagedInstanceCore attachment, EC2 assume role trust policy.", "AWS SSM Session Manager connection established without SSH keys; S3 access without static credentials."],
        ["EC2 Compute & Host", "aws_instance 'ticketdesk-poc-app-server' (t3.micro, AL2023, 20GB gp3) in terraform/ec2.tf.", "IAM profile association, zero inbound security group rules, user_data bootstrap.", "Instance i-06b006e5c734c07b2 3/3 health checks passed; SSM managed node 'Online'."],
        ["Production Service & Proxy", "deploy/ticketdesk.service, deploy/nginx-ticketdesk.conf, deploy/install.sh, deploy/rollback.sh.", "systemd ProtectHome=true, NoNewPrivileges=true, user ticketdesk, Nginx proxy_pass to 127.0.0.1:8000.", "sudo systemctl status ticketdesk active (running); curl -i http://127.0.0.1/health returns HTTP 200 OK."],
        ["S3 Attachment Download Fix", "Fixed CORS download failure across backend (app/storage.py) and UI (app/static/index.html) in PR #8.", "?redirect=false parameter, ResponseContentDisposition presigning, native <a> anchor DOM trigger.", "Unit tests test_attachment_prefix.py passed (10/10); attachment download verified in browser via SSM port-forwarding."],
        ["Release Management", "Coordinated pull requests, verified CI checks, resolved dependency issues, merged PR #1, #2, #3, #4, #8.", "Branch protection, release hygiene, deployment operational runbook (docs/ec2-deployment-runbook.md).", "Git log confirms clean commit graph (31 commits); GitHub Actions green (8/8 workflow runs)."]
    ]
    add_table(doc, ind_headers, ind_rows)

'''

sec16_injection = '''    # --------------------------------------------------------------------------
    # 16.3 STEP-BY-STEP TROUBLESHOOTING PROCEDURES & DIAGNOSTICS REFERENCE
    # --------------------------------------------------------------------------
    add_h2(doc, "16.3 Step-by-Step Troubleshooting Procedures & Diagnostics Reference")
    add_p(doc, "To ensure operational reliability during evaluation and production support, the following standardized troubleshooting procedures were developed and verified:")

    add_bullet(doc, "Execute 'sudo systemctl status ticketdesk' to inspect active state, PID, memory usage, and recent log messages. If failed, execute 'sudo journalctl -u ticketdesk -n 100 --no-pager' to inspect full Python stack traces, missing dependencies, or syntax errors.", "Uvicorn Service Failure: ")
    add_bullet(doc, "Execute 'sudo nginx -t' to validate configuration syntax. Inspect '/var/log/nginx/ticketdesk.error.log' for upstream connection refused errors (indicating Uvicorn is down) or client request entity too large errors (indicating file exceeds 10MB limit).", "Nginx Proxy Diagnostics: ")
    add_bullet(doc, "Execute 'psql -h <RDS_ENDPOINT> -U ticketdesk_admin -d ticketdesk' from the EC2 terminal to verify PostgreSQL connectivity. If connection times out, verify that the RDS security group includes an inbound rule for port 5432 referencing the EC2 security group ID.", "RDS Database Unreachability: ")
    add_bullet(doc, "Verify that the SSM agent is active via 'sudo systemctl status amazon-ssm-agent'. Verify that the EC2 instance profile has 'AmazonSSMManagedInstanceCore' attached and that the public subnet route table has an active route to 0.0.0.0/0 via the Internet Gateway.", "SSM Session Disconnects: ")
    add_bullet(doc, "Inspect the browser developer tools Network tab. If a pre-signed URL download fails with CORS errors, verify that '?redirect=false' was passed to the download endpoint and that the anchor element trigger was executed in index.html.", "S3 Download Inconsistencies: ")

    # --------------------------------------------------------------------------
    # 16.4 TECHNICAL EVALUATION Q&A (EVALUATOR VIVA DEFENSE)
    # --------------------------------------------------------------------------
    add_h2(doc, "16.4 Technical Evaluation Q&A (Evaluator Viva Defense)")
    add_p(doc, "The following 10 in-depth technical questions represent direct evaluator inquiries regarding the cloud infrastructure, deployment, and security components engineered by Vasantha Kumari S, accompanied by verified technical answers:")

    qa_list = [
        ("Q1: Why did you place the RDS PostgreSQL instance in private subnets, and how does the application communicate with it?",
         "Data stores should never be directly accessible from the public internet to eliminate attack vectors such as brute-force database attacks, unauthorized probing, and automated port-scanning. In our architecture, the RDS instance resides in a dedicated aws_db_subnet_group spanning two private subnets (CIDR 10.0.2.0/24 and 10.0.3.0/24) with no route to the Internet Gateway. The EC2 application server resides in the public subnet (10.0.1.0/24) within the same VPC. Communication occurs entirely over AWS's internal private network. Furthermore, the RDS security group allows inbound traffic on port 5432 strictly from the EC2 security group ID (security_groups = [aws_security_group.app_sg.id]), guaranteeing zero external network exposure."),
        
        ("Q2: Why did you replace traditional SSH (Port 22) access with AWS Systems Manager (SSM) Session Manager?",
         "Eliminating SSH (port 22) provides four decisive security benefits: (1) Zero Inbound Attack Surface: The EC2 security group has NO inbound rules configured, eliminating port 22 exposure to internet scanners. (2) Keyless Authentication: Operators do not generate, manage, or rotate SSH private key pairs (.pem files), removing the risk of lost or leaked keys. (3) IAM-Governed RBAC: Access is granted through AWS IAM policies, allowing organization-level authorization, MFA enforcement, and instant revocation. (4) Auditability: Every SSM session and executed command can be logged to AWS CloudWatch Logs and AWS CloudTrail for compliance auditing."),

        ("Q3: How does the application upload and download attachments to Amazon S3 securely without making the S3 bucket public?",
         "The S3 bucket enforces aws_s3_bucket_public_access_block with all four block settings enabled, preventing any public reads or writes. File operations are secured using two distinct mechanisms: (1) Server-Side Uploads: The FastAPI backend running on EC2 assumes an IAM Instance Profile (ticketdesk-poc-ec2-profile) containing an inline least-privilege policy granting s3:PutObject on arn:aws:s3:::<bucket>/attachments/*. The application streams uploaded files directly to S3 using the AWS Boto3 SDK, requiring zero hardcoded AWS credentials or API keys. (2) Client-Side Downloads: The application generates pre-signed S3 URLs using Boto3's generate_presigned_url('get_object') with a cryptographic signature valid for 300 seconds (5 minutes). This grants time-limited, read-only access directly to the specific object without modifying bucket permissions."),

        ("Q4: What was the technical root cause of the S3 attachment download failure, and how did your PR #8 fix it?",
         "Originally, the /api/tickets/{id}/attachment endpoint returned an HTTP 307 Temporary Redirect to the presigned S3 URL. When the frontend executed fetch(downloadUrl), the browser followed the HTTP 307 redirect automatically to the Amazon S3 origin. Because the private S3 bucket had no Cross-Origin Resource Sharing (CORS) configuration, the browser's JavaScript sandbox blocked the response with 'TypeError: Failed to fetch'. In PR #8 (commit c9b4fc4), I resolved this by: (1) Modifying the backend endpoint in app/storage.py to accept ?redirect=false, returning { 'download_url': presigned_url } as JSON instead of an HTTP 307 redirect. (2) Adding ResponseContentDisposition='attachment; filename=...' to Boto3's presigning parameters to enforce browser file download headers. (3) Updating app/static/index.html to create a dynamic hidden <a> anchor element with href=data.download_url and programmatically trigger .click(). Native HTML anchor navigation bypasses JavaScript CORS restrictions, allowing seamless file downloads."),

        ("Q5: Why did you configure systemd with ProtectHome=true, and what operational issue did this cause during PR #8 deployment?",
         "ProtectHome=true is a systemd security hardening directive that renders /root, /home, and /run/user completely inaccessible and empty to the service process. This guarantees that if the web application or a third-party dependency is compromised via an RCE vulnerability, the attacker cannot read files, private keys, or credentials stored in users' home directories. During PR #8 deployment, the operator pulled the latest Git commits into /home/ssm-user/project-ticketdesk, but the application continued to serve old code. Because ticketdesk.service executed from /opt/ticketdesk and had ProtectHome=true enabled, Uvicorn was isolated from /home/ssm-user/ and could not see or execute code from there. The issue was resolved by syncing the updated code into /opt/ticketdesk/app/, resetting ownership to ticketdesk:ticketdesk, and restarting the service."),

        ("Q6: How does the event-driven AWS Lambda processor get triggered when an attachment is uploaded?",
         "The integration is configured via Terraform in terraform/s3.tf using an aws_s3_bucket_notification resource. When an attachment is uploaded to S3, an s3:ObjectCreated:* event is emitted. The notification rule filters for events where the object key begins with attachments/ and routes the event to aws_lambda_function.attachment_processor. In terraform/lambda.tf, an aws_lambda_permission resource grants the S3 bucket principal (s3.amazonaws.com) permission to invoke the Lambda function (lambda:InvokeFunction). Upon invocation, the Lambda handler parses the S3 bucket and URL-decoded object key from the event records, determines the MIME type, records upload latency, and logs structured JSON metadata to Amazon CloudWatch Logs."),

        ("Q7: What is the role of Nginx in front of Uvicorn, and why not expose Uvicorn directly to clients?",
         "Running Nginx as a reverse proxy in front of the Uvicorn ASGI server provides multiple critical production benefits: (1) Security & Buffering: Nginx buffers slow client requests and prevents slowloris attacks from tying up Uvicorn worker threads. (2) Privilege Separation: Nginx binds to privileged port 80, while Uvicorn runs as an unprivileged service user (ticketdesk) bound to 127.0.0.1:8000. (3) Security Header Enforcement: Nginx injects protective HTTP headers (X-Frame-Options: SAMEORIGIN, X-Content-Type-Options: nosniff, X-XSS-Protection) into every response. (4) Request Sizing & Filtering: Nginx enforces client_max_body_size 10M, rejecting oversized file uploads at the network edge before they consume application memory. (5) Static Asset Efficiency: Nginx can serve static frontend assets directly with kernel-level caching (sendfile on), offloading Python from handling static I/O."),

        ("Q8: How does your rollback script (deploy/rollback.sh) guarantee safe recovery in the event of a faulty deployment?",
         "When deploy/install.sh executes a deployment, it creates an atomic backup of the current /opt/ticketdesk directory at /opt/ticketdesk_backups/ticketdesk_backup_<timestamp>. If a newly deployed version fails health verification, deploy/rollback.sh executes the following sequence: (1) Stops ticketdesk.service. (2) Identifies the most recent valid backup in /opt/ticketdesk_backups/. (3) Restores the backup directory to /opt/ticketdesk. (4) Validates permissions and ownership (ticketdesk:ticketdesk). (5) Restarts ticketdesk.service. (6) Executes health verification (curl -f http://127.0.0.1:8000/health) with automated timeout retries. If the health check fails, the script exits with code 1, providing deterministic recovery within seconds."),

        ("Q9: How did you ensure database security and prevent accidental loss of production data in Terraform?",
         "We implemented three layers of safety in terraform/rds.tf: (1) Accidental Deletion Protection: Configured deletion_protection = true, which causes AWS to reject any DeleteDBInstance API call from Terraform or the AWS Console until explicitly toggled off. (2) Final Snapshot Requirement: Configured skip_final_snapshot = false and set final_snapshot_identifier = 'ticketdesk-poc-db-final-snapshot', guaranteeing that an automated snapshot is taken before any deletion occurs. (3) Encryption at Rest: Enabled storage_encrypted = true using AWS managed KMS encryption (aws/rds), ensuring all database blocks, automated backups, and temporary files are encrypted on EBS."),

        ("Q10: If traffic scales significantly, how should this single-instance EC2 architecture evolve for production?",
         "The production evolution roadmap consists of four architectural enhancements: (1) High Availability Compute: Move the EC2 instance into private application subnets behind an Application Load Balancer (ALB) distributed across at least two Availability Zones, managed by an Auto Scaling Group (ASG) scaling on CPU/request count. (2) Database Scaling: Enable Multi-AZ deployment for Amazon RDS with automatic standby failover, and configure RDS Read Replicas to offload read-heavy ticket queries. (3) Edge Acceleration & CDN: Place Amazon CloudFront in front of the ALB and S3 bucket to provide global edge caching, DDoS protection via AWS Shield, and AWS WAF rate-limiting. (4) Centralized Secrets & CI/CD: Migrate .env credentials to AWS Secrets Manager with automatic credential rotation, and deploy code updates via AWS CodeDeploy or Systems Manager Run Command triggered directly from GitHub Actions.")
    ]

    for q, a in qa_list:
        add_callout(doc, a, title=q)

'''

with open(r"C:\Users\vasan\Downloads\project-ticketdesk\scripts\build_full_poc_word.py", "r", encoding="utf-8") as f:
    content = f.read()

target1 = "    # 6. DEPLOYMENT READINESS CHECKLIST"
if target1 in content:
    content = content.replace(target1, sec5_injection + target1)
    print("Injected Section 5.3 successfully.")
else:
    print("Error: target1 not found.")

target2 = "    # 17. COMPLETE GIT COMMIT HISTORY"
if target2 in content:
    content = content.replace(target2, sec16_injection + target2)
    print("Injected Sections 16.3 and 16.4 successfully.")
else:
    print("Error: target2 not found.")

with open(r"C:\Users\vasan\Downloads\project-ticketdesk\scripts\build_full_poc_word.py", "w", encoding="utf-8") as f:
    f.write(content)

print("Updated build_full_poc_word.py cleanly.")

