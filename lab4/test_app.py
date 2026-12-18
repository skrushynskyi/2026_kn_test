import json
import sqlite3
from contextlib import closing

import pytest

from app import create_app, export_tasks, init_db, load_tasks_file


@pytest.fixture
def db_path(tmp_path):
    return tmp_path / "test.db"


@pytest.fixture
def export_path(tmp_path):
    return tmp_path / "tasks.json"


@pytest.fixture
def client(db_path, export_path):
    app = create_app(db_path, export_path)
    app.config["TESTING"] = True
    return app.test_client()


def db_rows(db_path):
    with closing(sqlite3.connect(db_path)) as conn:
        return conn.execute("SELECT id, title FROM tasks ORDER BY id").fetchall()


def test_init_db_creates_table(db_path):
    init_db(db_path)
    with closing(sqlite3.connect(db_path)) as conn:
        tables = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
    assert ("tasks",) in tables


def test_create_task(client, db_path):
    response = client.post("/tasks", json={"title": "Вивчити pytest"})

    assert response.status_code == 201
    assert response.get_json() == {"id": 1, "title": "Вивчити pytest"}
    assert db_rows(db_path) == [(1, "Вивчити pytest")]


def test_two_tasks_order_in_db(client, db_path):
    client.post("/tasks", json={"title": "Перше"})
    client.post("/tasks", json={"title": "Друге"})

    assert db_rows(db_path) == [(1, "Перше"), (2, "Друге")]


def test_list_tasks(client):
    client.post("/tasks", json={"title": "Завдання А"})

    response = client.get("/tasks")

    assert response.status_code == 200
    assert response.get_json() == [{"id": 1, "title": "Завдання А"}]


def test_create_task_without_title(client, db_path):
    response = client.post("/tasks", json={})

    assert response.status_code == 400
    assert "error" in response.get_json()
    assert db_rows(db_path) == []


@pytest.mark.parametrize("payload", [{"title": ""}, {"title": "   "}, {"title": 5}, {"name": "x"}])
def test_create_task_invalid_title(client, db_path, payload):
    response = client.post("/tasks", json=payload)

    assert response.status_code == 400
    assert db_rows(db_path) == []



def test_export_tasks_to_json(client, export_path):
    client.post("/tasks", json={"title": "Вивчити pytest"})
    client.post("/tasks", json={"title": "Написати звіт"})

    response = client.post("/export")

    assert response.status_code == 200
    assert response.get_json() == {"exported": 2}
    assert json.loads(export_path.read_text(encoding="utf-8")) == [
        {"id": 1, "title": "Вивчити pytest"},
        {"id": 2, "title": "Написати звіт"},
    ]


def test_export_empty_list(db_path, export_path):
    init_db(db_path)

    count = export_tasks(db_path, export_path)

    assert count == 0
    assert load_tasks_file(export_path) == []


def test_load_corrupted_json_file(export_path):
    export_path.write_text("{це не json", encoding="utf-8")

    with pytest.raises(ValueError, match="Пошкоджений"):
        load_tasks_file(export_path)



def test_delete_task_removes_from_db_and_json(client, db_path, export_path):
    client.post("/tasks", json={"title": "Залишити"})
    client.post("/tasks", json={"title": "Видалити"})
    client.post("/export")
    assert len(load_tasks_file(export_path)) == 2

    response = client.delete("/tasks/2")

    assert response.status_code == 200
    assert response.get_json() == {"deleted": 2}
    assert db_rows(db_path) == [(1, "Залишити")]
    assert load_tasks_file(export_path) == [{"id": 1, "title": "Залишити"}]


def test_delete_missing_task(client):
    response = client.delete("/tasks/999")

    assert response.status_code == 404
    assert "error" in response.get_json()
