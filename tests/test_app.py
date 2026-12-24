import pytest
from app import app, tasks


@pytest.fixture
def client():
    app.config["TESTING"] = True

    tasks.clear()
    tasks.extend([
        {"id": 1, "title": "Learn Linux", "completed": False},
        {"id": 2, "title": "Learn Docker", "completed": False}
    ])

    with app.test_client() as client:
        yield client


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_get_tasks(client):
    response = client.get("/tasks")

    assert response.status_code == 200
    assert len(response.json) == 2


def test_create_task(client):
    response = client.post(
        "/tasks",
        json={"title": "Learn pytest"}
    )

    assert response.status_code == 201
    assert response.json["title"] == "Learn pytest"


def test_create_task_invalid_title(client):
    response = client.post(
        "/tasks",
        json={"title": ""}
    )

    assert response.status_code == 400
    assert "error" in response.json


def test_update_task(client):
    response = client.put(
        "/tasks/1",
        json={"completed": True}
    )

    assert response.status_code == 200
    assert response.json["completed"] is True


def test_delete_task(client):
    response = client.delete("/tasks/1")

    assert response.status_code == 200
