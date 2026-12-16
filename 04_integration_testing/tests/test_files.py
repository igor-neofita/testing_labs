"""Інтеграція SQLite + JSON-файл: export_tasks і load_exported_tasks на реальних файлах у tmp_path."""
import json
import sqlite3
from contextlib import closing

import pytest

from app import export_tasks, init_db, load_exported_tasks

pytestmark = pytest.mark.integration


def insert(db_path, *titles):
    with closing(sqlite3.connect(db_path)) as connection, connection:
        connection.executemany("INSERT INTO tasks (title) VALUES (?)", [(t,) for t in titles])


@pytest.fixture
def db_path(paths):
    path, _ = paths
    init_db(path)
    return path


def test_export_tasks_writes_rows(db_path, paths):
    _, export_path = paths
    insert(db_path, "Перше", "Друге")

    assert export_tasks(db_path, export_path) == 2
    assert json.loads(export_path.read_text(encoding="utf-8")) == [
        {"id": 1, "title": "Перше"},
        {"id": 2, "title": "Друге"},
    ]


def test_export_keeps_cyrillic_readable(db_path, paths):
    _, export_path = paths
    insert(db_path, "Їжак")
    export_tasks(db_path, export_path)
    assert "Їжак" in export_path.read_text(encoding="utf-8")  # не Ї...


# ⭐ порожній список
def test_export_empty_database(db_path, paths):
    _, export_path = paths
    assert export_tasks(db_path, export_path) == 0
    assert export_path.read_text(encoding="utf-8") == "[]"
    assert load_exported_tasks(export_path) == []


# ⭐ пошкоджений JSON-файл
@pytest.mark.parametrize(
    "content",
    ['[{"id": 1, "title": "Обрізано', "", "not json", "{,}"],
    ids=["truncated", "empty-file", "text", "bad-syntax"],
)
def test_load_corrupted_json(paths, content):
    _, export_path = paths
    export_path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError, match="Пошкоджений JSON"):
        load_exported_tasks(export_path)


@pytest.mark.parametrize(
    "content",
    ['{"id": 1, "title": "a"}', "[1, 2]", '[{"id": 1}]', '[{"id": 1, "title": "a", "x": 0}]'],
    ids=["object-not-list", "numbers", "no-title", "extra-key"],
)
def test_load_wrong_structure(paths, content):
    _, export_path = paths
    export_path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError, match="список об'єктів"):
        load_exported_tasks(export_path)


def test_export_overwrites_corrupted_file(db_path, paths):
    """Пошкоджений файл від попереднього запуску не заважає: експорт його перезаписує."""
    _, export_path = paths
    export_path.write_text('[{"id": 1, "title": "Обрізано', encoding="utf-8")
    insert(db_path, "Нове")

    export_tasks(db_path, export_path)

    assert load_exported_tasks(export_path) == [{"id": 1, "title": "Нове"}]


def test_load_missing_file(paths):
    _, export_path = paths
    with pytest.raises(FileNotFoundError):
        load_exported_tasks(export_path)
