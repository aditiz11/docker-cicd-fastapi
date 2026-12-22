
import os
from uuid import uuid4

import boto3
from botocore.exceptions import ClientError
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field


AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")
TABLE_NAME = os.getenv("DYNAMODB_TABLE", "cloud-task-manager-tasks")


def get_tasks_table():
    endpoint_url = os.getenv("DYNAMODB_ENDPOINT_URL")

    dynamodb = boto3.resource(
        "dynamodb",
        region_name=AWS_REGION,
        endpoint_url=endpoint_url
    )

    return dynamodb.Table(TABLE_NAME)

app = FastAPI(
    title="Cloud Task Management API",
    description="A containerized REST API using Amazon DynamoDB.",
    version="3.0.0"
)


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=500)


class TaskUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=500)
    completed: bool


@app.get("/")
def home():
    return {
        "message": "Welcome to the Cloud Task Management API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/api/info")
def application_info():
    return {
        "application": "Cloud Task Management API",
        "version": "3.0.0",
        "environment": "development"
    }


@app.post("/tasks", status_code=status.HTTP_201_CREATED)
def create_task(task: TaskCreate):
    task_id = str(uuid4())

    item = {
        "id": task_id,
        "title": task.title,
        "description": task.description,
        "completed": False
    }

    table = get_tasks_table()
    table.put_item(Item=item)

    return item


@app.get("/tasks")
def list_tasks():
    table = get_tasks_table()

    response = table.scan()
    tasks = response.get("Items", [])

    while "LastEvaluatedKey" in response:
        response = table.scan(
            ExclusiveStartKey=response["LastEvaluatedKey"]
        )
        tasks.extend(response.get("Items", []))

    return tasks


@app.get("/tasks/{task_id}")
def get_task(task_id: str):
    table = get_tasks_table()
    response = table.get_item(Key={"id": task_id})

    item = response.get("Item")

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return item


@app.put("/tasks/{task_id}")
def update_task(task_id: str, task: TaskUpdate):
    table = get_tasks_table()

    try:
        response = table.update_item(
            Key={"id": task_id},
            UpdateExpression=(
                "SET title = :title, "
                "description = :description, "
                "completed = :completed"
            ),
            ExpressionAttributeValues={
                ":title": task.title,
                ":description": task.description,
                ":completed": task.completed
            },
            ConditionExpression="attribute_exists(id)",
            ReturnValues="ALL_NEW"
        )

        return response["Attributes"]

    except ClientError as error:
        if error.response["Error"]["Code"] == "ConditionalCheckFailedException":
            raise HTTPException(
                status_code=404,
                detail="Task not found"
            )

        raise


@app.delete("/tasks/{task_id}")
def delete_task(task_id: str):
    table = get_tasks_table()

    response = table.delete_item(
        Key={"id": task_id},
        ReturnValues="ALL_OLD"
    )

    if "Attributes" not in response:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {"message": "Task deleted successfully"}
