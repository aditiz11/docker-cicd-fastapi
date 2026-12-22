# AWS Containerized Task Management Platform

A containerized REST API built with **Python, FastAPI and Docker**, deployed on **Amazon ECS Fargate** with **Amazon ECR, Application Load Balancer, DynamoDB and Terraform**.

The project also includes a **GitHub Actions CI pipeline** for automated testing, Docker image building and vulnerability scanning using Trivy, with Docker Hub publishing on pushes to the `main` branch.

## Project Overview

This project demonstrates how to build, containerize, test and deploy a Python application on AWS using Infrastructure as Code.

The application provides task management functionality through REST API endpoints. Task records are stored in Amazon DynamoDB, and the containerized application runs as an ECS Fargate service behind an Application Load Balancer.

Terraform provisions the AWS infrastructure, while GitHub Actions automates application testing and container security checks.

The AWS environment was deployed for demonstration and verification, then destroyed to avoid ongoing infrastructure costs.

## Architecture

### AWS application architecture

```mermaid
flowchart TD
    A[Client] --> B[Application Load Balancer]
    B --> C[ECS Fargate Service]
    C --> D[FastAPI Container]
    D --> E[DynamoDB]
    F[Amazon ECR] --> C
    G[IAM Task Role] --> D
    H[Terraform] --> I[AWS Infrastructure]
    I --> B
    I --> C
    I --> D
    I --> E
```

### CI and container delivery workflow

```mermaid
flowchart TD
    A[Developer Push or Pull Request] --> B[GitHub Actions]
    B --> C[Install Python Dependencies]
    C --> D[Run Pytest]
    D -->|Pass| E[Build Docker Image]
    E --> F[Inspect Dependencies]
    F --> G[Trivy Vulnerability Scan]
    G -->|Pass| H{Push to main?}
    H -->|Yes| I[Build and Push Docker Image to Docker Hub]
    H -->|No| J[CI and Security Checks Complete]
```

**Important:** Terraform deployment to AWS is a separate infrastructure deployment process. The GitHub Actions workflow does not automatically deploy the application to ECS.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Application development |
| FastAPI | REST API framework |
| Pydantic | Request validation |
| Uvicorn | ASGI application server |
| Boto3 | AWS SDK for Python |
| Amazon DynamoDB | Persistent task storage |
| Docker | Application containerization |
| Amazon ECR | AWS container image registry |
| Amazon ECS Fargate | Container orchestration |
| Application Load Balancer | Application traffic routing |
| Amazon VPC | Network isolation and connectivity |
| AWS IAM | Access control and permissions |
| Terraform | Infrastructure as Code |
| GitHub Actions | CI/CD automation |
| Trivy | Container vulnerability scanning |
| Pytest | Automated testing |
| Docker Hub | Container image publishing |

## Application Features

The FastAPI application supports:

- Create a task.
- Retrieve all tasks.
- Retrieve a task by ID.
- Update task details and completion status.
- Delete a task.
- Validate incoming request data.
- Handle missing task records with HTTP 404 responses.
- Retrieve task records across DynamoDB scan pages.

### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application welcome message |
| GET | `/health` | Application health response |
| GET | `/api/info` | Application information |
| POST | `/tasks` | Create a task |
| GET | `/tasks` | List all tasks |
| GET | `/tasks/{task_id}` | Retrieve a task |
| PUT | `/tasks/{task_id}` | Update a task |
| DELETE | `/tasks/{task_id}` | Delete a task |

Interactive API documentation is available at `/docs`.

### DynamoDB Integration

The application uses Boto3 to communicate with Amazon DynamoDB.

Task records contain:

- `id`
- `title`
- `description`
- `completed`

The application reads AWS configuration from environment variables:

- `AWS_REGION`
- `DYNAMODB_TABLE`
- `DYNAMODB_ENDPOINT_URL` (optional, for a local DynamoDB endpoint)

The ECS task receives AWS permissions through its IAM task role instead of embedding AWS credentials in the application.

## AWS Infrastructure

The infrastructure was provisioned using Terraform in the Mumbai AWS region (`ap-south-1`).

| AWS Service | Implementation |
|---|---|
| Amazon VPC | Custom application network |
| Public Subnets | Application networking across two Availability Zones |
| Internet Gateway | Internet connectivity |
| Route Tables | Subnet traffic routing |
| DynamoDB Gateway Endpoint | Private connectivity to DynamoDB from the VPC |
| Security Groups | Network access restrictions |
| Amazon ECR | Container image storage |
| Amazon ECS | Container service management |
| AWS Fargate | Managed container execution |
| Application Load Balancer | HTTP traffic distribution |
| Amazon DynamoDB | Task data storage |
| AWS IAM | Task and execution role permissions |

### Container Deployment

The application was deployed as an ECS Fargate service with:

- 256 CPU units.
- 512 MiB memory.
- One desired running task.
- A public Application Load Balancer.
- Container traffic on port `8000`.
- Load balancer health checks using `/health`.

The container image was stored in Amazon ECR and referenced by the ECS task definition.

### IAM Security

Separate IAM roles were configured for ECS task execution and application access.

The application task role was granted the DynamoDB permissions required for task operations, scoped to the application table.

The ECS execution role was configured with the permissions required to retrieve the container image from ECR and start the task.

### Infrastructure as Code

Terraform was used to define and manage:

- Networking resources.
- Security groups.
- IAM roles and policies.
- ECR repository.
- DynamoDB table.
- ECS cluster, task definition and service.
- Application Load Balancer, target group and listener.

Terraform formatting, validation and deployment planning were completed before applying the infrastructure.

## Docker Implementation

The application is packaged using a Dockerfile based on Python 3.13 slim.

The image includes application dependencies, FastAPI application code and Uvicorn. It also creates and runs under a non-root application user.

### Build the Docker image

```powershell
docker build -t cloud-task-manager:3.5 .
```

### Run the container locally

```powershell
docker run -d --name cloud-task-manager -p 8000:8000 cloud-task-manager:3.5
```

### Verify the container

```powershell
docker ps
```

### Test the application

```powershell
curl http://localhost:8000/
curl http://localhost:8000/health
curl http://localhost:8000/docs
```

### Stop and remove the container

```powershell
docker stop cloud-task-manager
docker rm cloud-task-manager
```

## CI/CD and Container Security

The GitHub Actions workflow is located at:

`.github/workflows/ci-cd.yml`

### Continuous Integration

The test job:

1. Checks out the repository.
2. Sets up Python 3.13.
3. Installs application dependencies.
4. Executes the Pytest suite.

### Container Security Scanning

After successful tests, the security job:

1. Builds the Docker image.
2. Inspects selected Python package versions.
3. Runs `pip check`.
4. Scans the container image using Trivy.
5. Checks for HIGH and CRITICAL vulnerabilities.
6. Uses `ignore-unfixed: true` to exclude vulnerabilities without available fixes.
7. Fails the workflow when matching vulnerabilities are detected.

The scan covers operating system and library vulnerabilities.

### Docker Hub Publishing

The publish job runs only when changes are pushed to `main` and both preceding jobs pass.

It authenticates using GitHub repository secrets and publishes the Docker image to Docker Hub.

Required secrets:

| Secret | Purpose |
|---|---|
| `DOCKERHUB_USERNAME` | Docker Hub username |
| `DOCKERHUB_TOKEN` | Docker Hub access token |

Credentials are not hardcoded in the workflow.

## Testing and Validation

The project was validated through local tests and a temporary AWS deployment.

| Validation | Result |
|---|---|
| Python automated tests | 13 passed |
| Docker image build | Successful |
| Local container execution | Verified |
| Trivy HIGH/CRITICAL scan | Passed after dependency remediation |
| Terraform formatting | Passed |
| Terraform validation | Passed |
| Terraform deployment | Successful |
| ECS service | ACTIVE, one task running |
| Load balancer target health | Healthy |
| API health endpoint | Successful |
| API CRUD operations | Verified against DynamoDB |
| AWS cleanup | Terraform destroy completed |

The API was tested through Swagger UI and HTTP requests. Task creation, retrieval, updating and deletion were verified against the deployed DynamoDB table.

## Screenshots

The following screenshots demonstrate the application development, Docker containerization, CI/CD pipeline, AWS infrastructure deployment and API testing.

### 1. Docker and Local Application

**Docker image build**

![Docker build success](screenshots/docker-build-success.png)

**Running Docker container**

![Docker container running](screenshots/docker-container-running.png)

**Local API responses**

![Docker API responses](screenshots/docker-api-responses.png)

**FastAPI Swagger documentation**

![FastAPI Swagger UI](screenshots/fastapi-swagger-ui.png)

### 2. GitHub Actions and Docker Hub

**GitHub Actions CI/CD workflow**

![GitHub Actions success](screenshots/github-actions-success.png)

**Published Docker Hub image**

![Docker Hub image published](screenshots/dockerhub-image-published.png)

**Pulling the published Docker image**

![Docker Hub image pull](screenshots/dockerhub-image-pull.png)

### 3. AWS Infrastructure Deployment

**Terraform infrastructure deployment**

![Terraform apply success](screenshots/aws-terraform-apply-success.png)

**Terraform ECR repository creation**

![Terraform ECR apply](screenshots/aws-terraform-ecr-repo-apply-success.png)

**Amazon ECR repository and container image**

![AWS ECR repository](screenshots/aws-ecr-repository.png)

**Amazon ECS cluster**

![AWS ECS cluster](screenshots/aws-ecs-cluster.png)

**ECS cluster and service**

![AWS ECS cluster service](screenshots/aws-ecs-cluster-service.png)

**ECS service deployment**

![AWS ECS service deployment](screenshots/aws-ecs-service-deployment.png)

**Application Load Balancer healthy target**

![AWS ALB target healthy](screenshots/aws-alb-target-healthy.png)

**Amazon DynamoDB table**

![AWS DynamoDB table](screenshots/aws-dynamodb-table.png)

**AWS networking configuration**

![AWS EC2 networking](screenshots/aws-ec2-networking.png)

### 4. AWS Application and CRUD Testing

**Deployed FastAPI Swagger documentation**

![AWS API Swagger UI](screenshots/aws-api-swagger-ui.png)

**Create a task**

![AWS API create task](screenshots/aws-api-create-task.png)

**Retrieve a task by ID**

![AWS API get task](screenshots/aws-api-get-task.png)

**List tasks**

![AWS API list tasks](screenshots/aws-api-list-tasks.png)

**Update a task**

![AWS API update task](screenshots/aws-api-update-task.png)

**Delete a task**

![AWS API delete task](screenshots/aws-api-delete-task.png)

The AWS screenshots document a temporary deployment that was successfully tested and subsequently destroyed using Terraform.

## Project Structure

```text
docker-cicd-fastapi/
│
├── .github/
│   └── workflows/
│       └── ci-cd.yml
│
├── app/
│   └── main.py
│
├── tests/
│   └── test_main.py
│
├── scripts/
│   └── create_local_table.py
│
├── terraform/
│   ├── versions.tf
│   ├── providers.tf
│   ├── variables.tf
│   ├── networking.tf
│   ├── security.tf
│   ├── iam.tf
│   ├── ecr.tf
│   ├── dynamodb.tf
│   ├── ecs.tf
│   ├── load_balancer.tf
│   └── outputs.tf
│
├── screenshots/
│
├── .dockerignore
├── .gitignore
├── Dockerfile
├── requirements.txt
└── README.md
```

Terraform state files, plan files, local provider data and environment-specific variable files are excluded from version control.

## Terraform Deployment

Terraform deployment requires:

- Terraform CLI.
- AWS CLI.
- An AWS account with appropriate permissions.
- Docker image available in Amazon ECR.
- AWS credentials configured locally.

Initialize Terraform:

```powershell
terraform -chdir=terraform init
```

Validate the configuration:

```powershell
terraform -chdir=terraform fmt -check
terraform -chdir=terraform validate
```

Create a deployment plan using the appropriate ECR image URI:

```powershell
terraform -chdir=terraform plan "-var=image_uri=YOUR_ECR_IMAGE_URI"
```

Apply the reviewed plan when intentionally deploying the infrastructure.

**Important:** The AWS environment used for this project demonstration has already been destroyed. Do not run deployment commands unless you intentionally want to recreate billable resources.

## Infrastructure Cleanup

After completing a demonstration, destroy the Terraform-managed resources:

```powershell
terraform -chdir=terraform destroy "-var=image_uri=YOUR_ECR_IMAGE_URI"
```

Verify that the resources have been removed from the AWS account.

Destroying infrastructure stops further usage charges for the removed resources, but does not erase usage charges already incurred.

## Key Engineering Concepts Demonstrated

- REST API development with FastAPI.
- Python application testing and request validation.
- Docker image creation and container execution.
- Non-root container execution.
- AWS ECS Fargate deployment.
- Amazon ECR container image management.
- Application Load Balancer and target health checks.
- VPC networking and security groups.
- DynamoDB integration using Boto3.
- IAM roles and least-privilege permissions.
- Terraform infrastructure provisioning.
- Git branching and version control.
- GitHub Actions CI automation.
- Trivy container vulnerability scanning.
- Infrastructure cleanup and cost awareness.

## Current Limitations and Future Improvements

This project is a demonstration deployment, not a production-ready platform.

Potential improvements include:

- HTTPS using AWS Certificate Manager.
- CloudWatch application logs, metrics and alarms.
- ECS service auto scaling and multi-task availability.
- Improved health checks that verify database connectivity.
- DynamoDB query-based access patterns instead of full table scans for larger workloads.
- Automated AWS deployment through GitHub Actions using OIDC.
- More operational automation for backup verification and incident troubleshooting.