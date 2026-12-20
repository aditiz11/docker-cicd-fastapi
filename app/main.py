
from fastapi import FastAPI

app = FastAPI(
    title="Docker CI/CD FastAPI",
    description="A REST API demonstrating Docker and GitHub Actions CI/CD.",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to the Dockerized FastAPI application!",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.get("/api/info")
def application_info():
    return {
        "application": "Docker CI/CD FastAPI",
        "version": "1.0.0",
        "environment": "development"
    }
