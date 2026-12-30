import pytest
from app import app
from database import get_db_connection


@pytest.fixture
def client(monkeypatch):
    # Route all test database connections to taskmanager_test
    monkeypatch.setenv("DB_NAME", "taskmanager_test")

    app.config["TESTING"] = True

    # Create the test table and reset its data
    conn = get_db_connection()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    title VARCHAR(255) NOT NULL,
                    completed BOOLEAN NOT NULL DEFAULT FALSE,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
            """)

            cur.execute("TRUNCATE TABLE tasks RESTART IDENTITY;")

            cur.execute("""
                INSERT INTO tasks (title, completed)
                VALUES
                    ('Learn Linux', FALSE),
                    ('Learn Docker', FALSE);
            """)

        conn.commit()

    finally:
        conn.close()

    with app.test_client() as client:
        yield client


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "healthy"



def test_get_tasks(client):
    response = client.get("/tasks")

    assert response.status_code == 200
    assert isinstance(response.json, list)
    assert len(response.json) == 2


def test_create_task(client):
    response = client.post(
        "/tasks",
        json={"title": "Learn pytest"}
    )

    assert response.status_code == 201
    assert response.json["title"] == "Learn pytest"
    # Verify the record was actually saved in PostgreSQL
    check = client.get("/tasks")

    assert len(check.json) == 3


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
    check = client.get("/tasks")

    assert len(check.json) == 1
