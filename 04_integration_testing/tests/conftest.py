"""Спільні fixtures: кожен тест отримує ВЛАСНІ тимчасові БД і JSON-файл у tmp_path."""
import sqlite3
from contextlib import closing

import pytest

from app import create_app


@pytest.fixture
def paths(tmp_path):
    """Шляхи до тестових ресурсів; робоча БД користувача ніколи не використовується."""
    return tmp_path / "tasks.db", tmp_path / "tasks.json"


@pytest.fixture
def app(paths):
    db_path, export_path = paths
    application = create_app(db_path, export_path)
    application.config.update(TESTING=True)
    return application


@pytest.fixture
def client(app):
    """Тестовий клієнт Flask: справжні маршрути без запуску сервера."""
    with app.test_client() as test_client:
        yield test_client


@pytest.fixture
def db_rows(paths):
    """Читає таблицю tasks НАПРЯМУ з SQLite, в обхід застосунку."""
    db_path, _ = paths

    def read():
        with closing(sqlite3.connect(db_path)) as connection:
            return connection.execute("SELECT id, title FROM tasks ORDER BY id").fetchall()

    return read
