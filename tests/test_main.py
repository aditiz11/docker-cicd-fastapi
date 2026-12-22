
import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch

from app import main


@pytest.fixture
def mock_table():
    with patch("app.main.get_tasks_table") as mock_get_table:
        table = MagicMock()
        mock_get_table.return_value = table
        yield table


@pytest.fixture
def client(mock_table):
    with TestClient(main.app) as test_client:
        yield test_client


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_application_info(client):
    response = client.get("/api/info")
    assert response.status_code == 200
    assert response.json()["version"] == "3.0.0"


def test_create_task(client, mock_table):
    response = client.post(
        "/tasks",
        json={
            "title": "Learn AWS ECS",
            "description": "Understand container deployment"
        }
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Learn AWS ECS"
    assert response.json()["completed"] is False
    assert "id" in response.json()

    mock_table.put_item.assert_called_once()


def test_list_tasks(client, mock_table):
    mock_table.scan.return_value = {
        "Items": [
            {
                "id": "task-1",
                "title": "Task 1",
                "description": "",
                "completed": False
            },
            {
                "id": "task-2",
                "title": "Task 2",
                "description": "",
                "completed": True
            }
        ]
    }

    response = client.get("/tasks")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_task(client, mock_table):
    mock_table.get_item.return_value = {
        "Item": {
            "id": "task-1",
            "title": "Learn Docker",
            "description": "",
            "completed": False
        }
    }

    response = client.get("/tasks/task-1")

    assert response.status_code == 200
    assert response.json()["title"] == "Learn Docker"


def test_get_missing_task(client, mock_table):
    mock_table.get_item.return_value = {}

    response = client.get("/tasks/missing")

    assert response.status_code == 404


def test_update_task(client, mock_table):
    mock_table.update_item.return_value = {
        "Attributes": {
            "id": "task-1",
            "title": "Learn Docker and AWS",
            "description": "Study container deployment",
            "completed": True
        }
    }

    response = client.put(
        "/tasks/task-1",
        json={
            "title": "Learn Docker and AWS",
            "description": "Study container deployment",
            "completed": True
        }
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Learn Docker and AWS"
    assert response.json()["completed"] is True

    mock_table.update_item.assert_called_once()


def test_update_missing_task(client, mock_table):
    from botocore.exceptions import ClientError

    mock_table.update_item.side_effect = ClientError(
        {
            "Error": {
                "Code": "ConditionalCheckFailedException",
                "Message": "Task does not exist"
            }
        },
        "UpdateItem"
    )

    response = client.put(
        "/tasks/missing",
        json={
            "title": "Missing task",
            "description": "",
            "completed": False
        }
    )

    assert response.status_code == 404


def test_delete_task(client, mock_table):
    mock_table.delete_item.return_value = {
        "Attributes": {
            "id": "task-1",
            "title": "Temporary task",
            "description": "",
            "completed": False
        }
    }

    response = client.delete("/tasks/task-1")

    assert response.status_code == 200
    assert response.json()["message"] == "Task deleted successfully"


def test_delete_missing_task(client, mock_table):
    mock_table.delete_item.return_value = {}

    response = client.delete("/tasks/missing")

    assert response.status_code == 404


def test_create_task_with_invalid_data(client):
    response = client.post("/tasks", json={"title": ""})

    assert response.status_code == 422

def test_list_tasks_handles_pagination(client, mock_table):
    mock_table.scan.side_effect = [
        {
            "Items": [
                {
                    "id": "task-1",
                    "title": "Task 1",
                    "description": "",
                    "completed": False
                }
            ],
            "LastEvaluatedKey": {"id": "task-1"}
        },
        {
            "Items": [
                {
                    "id": "task-2",
                    "title": "Task 2",
                    "description": "",
                    "completed": True
                }
            ]
        }
    ]

    response = client.get("/tasks")

    assert response.status_code == 200
    assert len(response.json()) == 2
    assert mock_table.scan.call_count == 2