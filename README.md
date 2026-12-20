# Dockerized FastAPI Application with GitHub Actions CI/CD

A containerized Python REST API built using **FastAPI and Docker**, with an automated CI/CD pipeline using **GitHub Actions** to run tests, build Docker images, and publish them to Docker Hub.

## Project Overview

This project demonstrates how to develop, test, containerize, and automate the delivery of a Python API.

The application exposes three REST API endpoints. Docker packages the application and its dependencies into a portable image. GitHub Actions automatically runs the test suite and publishes the Docker image to Docker Hub when changes are pushed to the `main` branch.

## Architecture

```mermaid
flowchart TD
    A[Developer] --> B[GitHub Repository]
    B --> C[GitHub Actions]
    C --> D[Install Dependencies]
    D --> E[Run Pytest Tests]
    E -->|Tests Pass| F[Build Docker Image]
    F --> G[Authenticate with Docker Hub]
    G --> H[Push Docker Image]
    H --> I[Docker Hub Registry]
    I --> J[Pull and Run Container]
    J --> K[FastAPI Application]
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Application development |
| FastAPI | REST API framework |
| Uvicorn | ASGI application server |
| Pytest | Automated testing |
| Docker | Application containerization |
| Docker Hub | Container image registry |
| GitHub Actions | CI/CD automation |
| Git | Version control |

## Application Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Returns application welcome message |
| GET | `/health` | Checks application health |
| GET | `/api/info` | Returns application information |

Interactive API documentation is available at `/docs`.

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
├── screenshots/
│
├── .dockerignore
├── .gitignore
├── Dockerfile
├── requirements.txt
└── README.md
```

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/aditiz11/docker-cicd-fastapi.git
cd docker-cicd-fastapi
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the application

```bash
uvicorn app.main:app --reload
```

Open:

- API: http://127.0.0.1:8000/
- Health check: http://127.0.0.1:8000/health
- API information: http://127.0.0.1:8000/api/info
- Swagger documentation: http://127.0.0.1:8000/docs

## Run Automated Tests

Execute:

```bash
python -m pytest -v
```

The test suite validates all three API endpoints using FastAPI's TestClient.

**Test result: 3 passed.**

## Docker Implementation

### Build the Docker image

```bash
docker build -t fastapi-cicd-app:1.0 .
```

### Run the container

```bash
docker run -d --name fastapi-cicd-container -p 8000:8000 fastapi-cicd-app:1.0
```

### Verify the running container

```bash
docker ps
```

### Test the application

```bash
curl http://localhost:8000/
curl http://localhost:8000/health
curl http://localhost:8000/api/info
```

Open http://localhost:8000/docs to access the API documentation.

### Stop and remove the container

```bash
docker stop fastapi-cicd-container
docker rm fastapi-cicd-container
```

## CI/CD Pipeline with GitHub Actions

The workflow is defined in `.github/workflows/ci-cd.yml`.

It is triggered by:

- Pushes to the `main` branch.
- Pull requests targeting the `main` branch.

### Continuous Integration (CI)

The test job:

1. Checks out the GitHub repository.
2. Sets up Python 3.13.
3. Installs the project dependencies.
4. Runs the pytest test suite.
5. Stops the pipeline if tests fail.

### Continuous Delivery (CD)

After successful tests, the publish job runs only for pushes to `main`.

It:

1. Checks out the repository.
2. Sets up Docker Buildx.
3. Authenticates with Docker Hub.
4. Builds the Docker image.
5. Pushes the image to Docker Hub with the `latest` tag.

### GitHub Secrets

The following repository secrets are configured under:

**Settings → Secrets and variables → Actions**

| Secret | Purpose |
|---|---|
| `DOCKERHUB_USERNAME` | Docker Hub account username |
| `DOCKERHUB_TOKEN` | Docker Hub access token |

Credentials are not hardcoded in the workflow.

## Published Docker Image

The application image is publicly available on Docker Hub:

**Docker Hub Repository:**  
https://hub.docker.com/r/aditiy/fastapi-cicd-app

Pull the published image:

```bash
docker pull aditiy/fastapi-cicd-app:latest
```

Run it:

```bash
docker run -d --name fastapi-cicd-verify -p 8000:8000 aditiy/fastapi-cicd-app:latest
```

Test the endpoints at `http://localhost:8000`.

## Screenshots

The following screenshots document the local Docker build, container execution, automated pipeline, and published image.

| Screenshot | Description |
|---|---|
| `screenshots/docker-build-success.png` | Successful Docker image build |
| `screenshots/docker-container-running.png` | Running Docker container |
| `screenshots/docker-api-responses.png` | Successful API endpoint responses |
| `screenshots/fastapi-swagger-ui.png` | FastAPI Swagger documentation |
| `screenshots/github-actions-success.png` | Successful GitHub Actions workflow |
| `screenshots/dockerhub-image-published.png` | Published Docker Hub image and latest tag |
| `screenshots/dockerhub-image-pull.png` | Successful pull of published image |

## Key Concepts Demonstrated

- Developing REST APIs using FastAPI.
- Writing automated tests with pytest.
- Creating Docker images using a Dockerfile.
- Running containerized applications.
- Configuring GitHub Actions workflows.
- Separating CI testing from CD publishing.
- Managing credentials through GitHub repository secrets.
- Publishing and retrieving Docker images from Docker Hub.

## Future Improvements

- Add API request validation and additional endpoints.
- Introduce application configuration for different environments.
- Add container health checks.
- Add Docker image versioning using Git commit tags.
- Extend the test suite with more edge cases.
- Add deployment to an AWS environment.

## Author

**Aditi Yerra**

- GitHub: https://github.com/aditiz11
- Project Repository: https://github.com/aditiz11/docker-cicd-fastapi