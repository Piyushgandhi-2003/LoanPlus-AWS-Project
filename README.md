# LoanPlus

LoanPlus is a learning/demo full-stack loan application built with HTML, CSS, JavaScript, Python Flask, MySQL on Amazon RDS, and AWS EC2.

> **Important scope note:** The uploaded source package did not include the ALB, target group, listener, launch template, or Auto Scaling Group configuration. The CloudFormation file in this repository is a **baseline network and single-instance example**, not a complete representation of any ALB/ASG deployment currently running in an AWS account. Add the actual ALB/ASG configuration only after exporting/recreating and reviewing it.

## Architecture

```mermaid
flowchart LR
    U[Browser] --> FE[Frontend EC2 / Nginx]
    FE -->|/api/* reverse proxy| BE[Private Backend EC2 / Gunicorn + Flask]
    BE -->|MySQL 3306| DB[(Private Amazon RDS MySQL)]
```

The frontend uses a same-origin `/api/...` URL. Nginx forwards those requests to the backend's **private** address. This avoids exposing the Flask service directly to the public internet and avoids browser CORS configuration for this same-origin flow.

## Repository layout

- `frontend/` — static HTML, CSS, JavaScript, and local image assets.
- `backend/` — Flask API, Python dependencies, SQL schema, and safe environment-variable example.
- `infrastructure/network-baseline.yaml` — region-aware baseline VPC, subnet, security-group, EC2, and RDS template.
- `nginx/default` — example Nginx static-site and API reverse-proxy configuration.
- `deployment_notes.txt` — deployment guidance.

## Application endpoints

- `GET /api/health` — health check.
- `POST /api/apply` — validates and stores a loan application in `loanplus_db.loan_applications`.

The backend uses parameterized SQL statements and reads database settings from environment variables. It does not contain production credentials.

## Local backend setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your own test database values. Do not commit it.
python app.py
```

For local testing, set the variables from `.env` in your shell or use a local environment loader that is not committed. The app listens on port 5000.

## Deployment notes

1. Create the VPC/subnets and security groups using a reviewed infrastructure template or your existing AWS setup.
2. Keep the RDS database private. Permit TCP 3306 only from the backend security group.
3. Permit backend TCP 5000 only from the trusted frontend/proxy security group.
4. Configure the backend environment variables in a protected file on the server (for example `/etc/loanplus/loanplus.env`) with restrictive permissions. Do not put secrets in Git, user data, AMI bake scripts, or this repository.
5. Run Flask through Gunicorn and manage it with systemd. Do not use Flask's development server in production.
6. Copy `frontend/` contents to the Nginx document root. Update `nginx/default`: replace `BACKEND_PRIVATE_IP` with the backend's private IP or private DNS name, then test with `sudo nginx -t` and reload Nginx.
7. Verify `/api/health`, then test a form submission and confirm the database row.

## CloudFormation baseline

`infrastructure/network-baseline.yaml` requires deployment parameters for the administrator CIDR, EC2 key pair, region-compatible AMI ID, and RDS master password. It has no default database password. Availability Zones are selected dynamically from the deployment region.

This baseline currently creates one frontend EC2 and one backend EC2. It does **not** create an ALB or ASG. It also does not create NAT Gateway or VPC endpoints; private instances therefore do not have general outbound internet access by default. Plan package installation/updates through a controlled path (for example a temporary NAT, VPC endpoints, or prebuilt AMIs).

The template enables RDS deletion protection and a one-day backup retention period. Review cost and cleanup implications before deploying a new stack. The template is a starting point and should be validated in CloudFormation before use.

## Security and privacy

- Never commit `.env`, real database passwords, AWS access keys, SSH private keys, or certificates.
- `.env.example` contains placeholders only.
- Restrict SSH to a trusted administrator IP, or prefer Systems Manager Session Manager where configured.
- Do not expose port 5000 or MySQL 3306 to `0.0.0.0/0`.
- This demo collects Aadhaar/UID and PAN-like fields. Do not use real personal data in a demo. A real financial application needs appropriate legal review, consent, encryption, access controls, retention/deletion controls, and data masking.
- The sample validates identifier formats only; it does not verify identity or creditworthiness.

## Validation before publishing

- Review `git status` and inspect every staged file.
- Confirm there are no real secrets, customer records, private keys, or account-specific infrastructure details.
- Validate the CloudFormation template in the target AWS region.
- Add the actual ALB/ASG design only when its real configuration and health checks are documented.
