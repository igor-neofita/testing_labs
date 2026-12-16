"""Інтеграція HTTP + SQLite: дані перевіряються безпосередньо в таблиці, а не лише у відповіді."""
import sqlite3
from contextlib import closing

import pytest

from app import create_app, init_db

pytestmark = pytest.mark.integration


def test_init_db_creates_table(paths):
    db_path, _ = paths
    init_db(db_path)
    with closing(sqlite3.connect(db_path)) as connection:
        columns = [row[1] for row in connection.execute("PRAGMA table_info(tasks)")]
    assert columns == ["id", "title"]


def test_init_db_is_idempotent_and_keeps_data(paths, db_rows):
    """Повторний create_app (перезапуск застосунку) не видаляє наявні дані."""
    db_path, export_path = paths
    create_app(db_path, export_path).test_client().post("/tasks", json={"title": "Залишитися"})

    create_app(db_path, export_path)

    assert db_rows() == [(1, "Залишитися")]


# ⭐ два завдання та їх порядок у базі
def test_two_tasks_order_in_database(client, db_rows):
    client.post("/tasks", json={"title": "Перше завдання"})
    client.post("/tasks", json={"title": "Друге завдання"})

    assert db_rows() == [(1, "Перше завдання"), (2, "Друге завдання")]


@pytest.mark.parametrize("run", [1, 2], ids=["first", "second"])
def test_each_test_starts_with_empty_database(client, db_rows, run):
    """Як у матеріалах групи: без tmp_path другий запуск побачив би дані першого."""
    assert db_rows() == []
    client.post("/tasks", json={"title": f"Запуск {run}"})
    assert db_rows() == [(1, f"Запуск {run}")]


def test_ids_not_reused_after_delete(client, db_rows):
    """AUTOINCREMENT: після видалення останнього завдання його id не видається повторно."""
    client.post("/tasks", json={"title": "A"})
    client.post("/tasks", json={"title": "B"})
    client.delete("/tasks/2")

    response = client.post("/tasks", json={"title": "C"})

    assert response.get_json()["id"] == 3
    assert db_rows() == [(1, "A"), (3, "C")]


def test_title_with_sql_characters_is_stored_as_text(client, db_rows):
    """Параметризований запит: лапки та SQL у назві зберігаються як звичайний текст."""
    title = "x'); DROP TABLE tasks; --"
    assert client.post("/tasks", json={"title": title}).status_code == 201
    assert db_rows() == [(1, title)]
