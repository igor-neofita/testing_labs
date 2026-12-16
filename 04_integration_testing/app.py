"""Flask-застосунок завдань: HTTP-запит -> SQLite -> JSON-файл.

Основа: it_college/example/testing/04_integration_testing/app.py.
Зміни (Неофіт Ігор, КН-310):
- з'єднання з SQLite закриваються явно (closing), бо `with sqlite3.connect()` лише
  фіксує транзакцію, а з'єднання лишається відкритим (ResourceWarning у прикладі);
- валідацію тіла запиту винесено в окрему функцію validate_title;
  неправильні типи (title не рядок, тіло не об'єкт) дають 400, а не 500;
- додано маршрут DELETE /tasks/<int:task_id> (README, 🔥);
- додано load_exported_tasks: читання експорту з перевіркою пошкодженого JSON (README, ⭐).
"""
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, jsonify, request


def _connect(db_path: Path):
    return closing(sqlite3.connect(db_path))


def init_db(db_path: Path) -> None:
    with _connect(db_path) as connection, connection:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS tasks "
            "(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL)"
        )


def fetch_tasks(db_path: Path) -> list[dict]:
    with _connect(db_path) as connection:
        rows = connection.execute("SELECT id, title FROM tasks ORDER BY id").fetchall()
    return [{"id": task_id, "title": title} for task_id, title in rows]


def export_tasks(db_path: Path, export_path: Path) -> int:
    """Перезаписує JSON-файл поточним списком завдань. Повертає кількість завдань."""
    tasks = fetch_tasks(db_path)
    export_path.write_text(json.dumps(tasks, ensure_ascii=False), encoding="utf-8")
    return len(tasks)


def load_exported_tasks(export_path: Path) -> list[dict]:
    """Читає експорт; пошкоджений або неправильний за структурою файл дає ValueError."""
    try:
        data = json.loads(export_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"Пошкоджений JSON-файл: {error.msg}") from None
    if not isinstance(data, list) or not all(
        isinstance(item, dict) and set(item) == {"id", "title"} for item in data
    ):
        raise ValueError("JSON-файл має містити список об'єктів {id, title}")
    return data


def validate_title(data) -> str:
    """Чиста функція (без БД і файлів): перевіряє тіло запиту і повертає title."""
    if not isinstance(data, dict):
        raise ValueError("Тіло запиту має бути JSON-об'єктом")
    title = data.get("title", "")
    if not isinstance(title, str):
        raise ValueError("Поле title має бути рядком")
    title = title.strip()
    if not title:
        raise ValueError("Поле title є обов'язковим")
    return title


def create_app(db_path: Path, export_path: Path) -> Flask:
    init_db(db_path)
    app = Flask(__name__)

    @app.get("/tasks")
    def get_tasks():
        return jsonify(fetch_tasks(db_path))

    @app.post("/tasks")
    def create_task():
        try:
            title = validate_title(request.get_json(silent=True))
        except ValueError as error:
            return jsonify({"error": str(error)}), 400

        with _connect(db_path) as connection, connection:
            task_id = connection.execute(
                "INSERT INTO tasks (title) VALUES (?)", (title,)
            ).lastrowid
        export_tasks(db_path, export_path)
        return jsonify({"id": task_id, "title": title}), 201

    @app.delete("/tasks/<int:task_id>")
    def delete_task(task_id: int):
        with _connect(db_path) as connection, connection:
            deleted = connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,)).rowcount
        if not deleted:
            return jsonify({"error": f"Завдання {task_id} не знайдено"}), 404
        export_tasks(db_path, export_path)
        return jsonify({"deleted": task_id}), 200

    return app
