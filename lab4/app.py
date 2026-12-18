import json
import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, jsonify, request


def _connect(db_path):
    return closing(sqlite3.connect(db_path))


def init_db(db_path):
    with _connect(db_path) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS tasks ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "title TEXT NOT NULL)"
        )
        conn.commit()


def get_tasks(db_path):
    with _connect(db_path) as conn:
        rows = conn.execute("SELECT id, title FROM tasks ORDER BY id").fetchall()
    return [{"id": row[0], "title": row[1]} for row in rows]


def export_tasks(db_path, export_path):
    tasks = get_tasks(db_path)
    Path(export_path).write_text(
        json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return len(tasks)


def load_tasks_file(export_path):
    try:
        return json.loads(Path(export_path).read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError("Пошкоджений JSON-файл") from error


def create_app(db_path, export_path):
    app = Flask(__name__)
    app.config["DB_PATH"] = str(db_path)
    app.config["EXPORT_PATH"] = str(export_path)
    init_db(app.config["DB_PATH"])

    @app.post("/tasks")
    def create_task():
        data = request.get_json(silent=True)
        title = data.get("title") if isinstance(data, dict) else None
        if not isinstance(title, str) or not title.strip():
            return jsonify({"error": "Поле title обов'язкове"}), 400

        with _connect(app.config["DB_PATH"]) as conn:
            cursor = conn.execute("INSERT INTO tasks (title) VALUES (?)", (title.strip(),))
            conn.commit()
            task_id = cursor.lastrowid
        return jsonify({"id": task_id, "title": title.strip()}), 201

    @app.get("/tasks")
    def list_tasks():
        return jsonify(get_tasks(app.config["DB_PATH"])), 200

    @app.post("/export")
    def export():
        count = export_tasks(app.config["DB_PATH"], app.config["EXPORT_PATH"])
        return jsonify({"exported": count}), 200

    @app.delete("/tasks/<int:task_id>")
    def delete_task(task_id):
        with _connect(app.config["DB_PATH"]) as conn:
            cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            conn.commit()
            deleted = cursor.rowcount
        if deleted == 0:
            return jsonify({"error": "Завдання не знайдено"}), 404
        export_tasks(app.config["DB_PATH"], app.config["EXPORT_PATH"])
        return jsonify({"deleted": task_id}), 200

    return app


if __name__ == "__main__":
    create_app("tasks.db", "tasks.json").run(debug=True)
