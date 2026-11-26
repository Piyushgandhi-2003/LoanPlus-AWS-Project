# LoanPlus

LoanPlus is a full-stack loan application project built with HTML, CSS, JavaScript, Python Flask, Amazon EC2, and Amazon RDS for MySQL.

## Project overview

The application allows users to view loan products and submit a loan application. The frontend communicates with a Flask backend, which stores application data in a MySQL database hosted on Amazon RDS.

## AWS services and infrastructure

The project uses the following AWS components:

- **Amazon EC2** — hosts the frontend and backend application workloads.
- **Application Load Balancer (ALB)** — created manually through the AWS Management Console.
- **EC2 Auto Scaling Group (ASG)** — created manually through the AWS Management Console to manage EC2 capacity.
- **Amazon RDS for MySQL** — stores loan application records.
- **Amazon VPC** — provides the network, public/private subnets, route tables, and security groups.
- **Amazon S3** — used in the original deployment for static image assets; local copies are also included in this repository.

> **Infrastructure provisioning note:** The ALB and Auto Scaling Group were created manually in the AWS Management Console, not through the CloudFormation template included in this repository. Their exact listener, target group, health-check, launch-template, and scaling-policy settings are therefore not defined by that template.

## Application architecture

```mermaid
flowchart TD
    User[User / Browser] --> LB[Application Load Balancer - created manually]
    LB --> ASG[EC2 capacity managed by Auto Scaling Group - created manually]
    ASG --> App[LoanPlus application tier]
    App --> DB[(Amazon RDS MySQL)]
```

The application frontend uses a same-origin `/api/...` request path. The supplied Nginx configuration demonstrates how requests can be reverse-proxied to the backend using its private address. Confirm that this configuration matches the actual routing in your deployed environment before using it.

## Repository structure

```text
LoanPlus/
├── backend/
│   ├── app.py
│   ├── requirements.txt
│   ├── schema.sql
│   └── .env.example
├── frontend/
│   ├── index.html
│   ├── apply.html
│   ├── script.js
│   ├── styles.css
│   └── images/
├── infrastructure/
│   └── network-baseline.yaml
├── nginx/
│   └── default
├── deployment_notes.txt
├── .gitignore
└── README.md
```

## Backend API endpoints

- `GET /api/health` — returns the backend health status.
- `POST /api/apply` — validates a loan application and stores it in the `loan_applications` table.

The backend uses parameterized SQL queries and reads database connection settings from environment variables.

## Run the backend locally

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` with your own test database settings. Do not commit `.env` or real credentials.

Start the development server:

```bash
python app.py
```

The local backend listens on port `5000`. For deployment, use Gunicorn rather than Flask's development server.

## Infrastructure template

`infrastructure/network-baseline.yaml` is a baseline CloudFormation template for the VPC, subnets, security groups, EC2 instances, and private RDS database.

It does **not** create the ALB or Auto Scaling Group because those resources were configured manually in the AWS Management Console. The template also does not represent every setting in the currently deployed AWS environment. Review and validate it in the target AWS Region before deploying it.

## Deployment notes

See [`deployment_notes.txt`](deployment_notes.txt) for the application deployment outline and Nginx reverse-proxy example.

Before using the Nginx configuration, replace `BACKEND_PRIVATE_IP` with the private IP address or private DNS name of the backend target, as appropriate for your deployment.

## Security notes

- Do not commit `.env` files, database passwords, AWS access keys, SSH private keys, or certificates.
- `.env.example` contains placeholders only.
- Restrict backend port `5000` to the trusted source security group.
- Restrict MySQL port `3306` to the backend security group.
- Do not expose database access publicly.
- Use only dummy data for testing. This demo includes Aadhaar/UID and PAN-like fields; a real financial application requires appropriate privacy, consent, encryption, access-control, and data-retention safeguards.

## Project status

This repository contains the application source code, local image assets, deployment guidance, and a baseline CloudFormation network template. The ALB and Auto Scaling Group are part of the AWS deployment and were created manually through the AWS Management Console.
