"""Інтеграція HTTP (Flask test client) + SQLite + JSON-файл: повний шлях даних."""
import json

import pytest

from app import load_exported_tasks

pytestmark = pytest.mark.integration


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


# --- позитивні сценарії ---
def test_create_task(client, paths, db_rows):
    _, export_path = paths

    response = client.post("/tasks", json={"title": "Вивчити pytest"})

    assert response.status_code == 201                                      # HTTP
    assert response.get_json() == {"id": 1, "title": "Вивчити pytest"}
    assert db_rows() == [(1, "Вивчити pytest")]                             # SQLite
    assert read_json(export_path) == [{"id": 1, "title": "Вивчити pytest"}]  # JSON-файл


def test_get_tasks_empty(client):
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.get_json() == []


def test_get_tasks_returns_in_creation_order(client):
    client.post("/tasks", json={"title": "Перше завдання"})
    client.post("/tasks", json={"title": "Друге завдання"})

    response = client.get("/tasks")

    assert response.status_code == 200
    assert [task["title"] for task in response.get_json()] == ["Перше завдання", "Друге завдання"]


def test_title_is_stripped_everywhere(client, paths, db_rows):
    _, export_path = paths
    response = client.post("/tasks", json={"title": "  Пробіли  "})
    assert response.get_json()["title"] == "Пробіли"
    assert db_rows() == [(1, "Пробіли")]
    assert read_json(export_path)[0]["title"] == "Пробіли"


# --- помилкові сценарії: 400, нічого не записано ---
@pytest.mark.parametrize(
    "kwargs",
    [
        {"json": {}},                                      # ⭐ без поля title
        {"json": {"title": ""}},
        {"json": {"title": "   "}},
        {"json": {"title": 123}},
        {"json": ["title"]},
        {"data": "not json", "content_type": "text/plain"},
        {"data": "{bad json", "content_type": "application/json"},
    ],
    ids=["no-title", "empty", "spaces", "title-int", "json-list", "not-json", "broken-json"],
)
def test_create_task_bad_request(client, paths, db_rows, kwargs):
    _, export_path = paths

    response = client.post("/tasks", **kwargs)

    assert response.status_code == 400
    assert "error" in response.get_json()
    assert db_rows() == []               # у базі нічого не з'явилось
    assert not export_path.exists()      # JSON-файл не створено


def test_bad_request_does_not_change_existing_export(client, paths):
    _, export_path = paths
    client.post("/tasks", json={"title": "Є"})
    before = export_path.read_text(encoding="utf-8")

    assert client.post("/tasks", json={}).status_code == 400

    assert export_path.read_text(encoding="utf-8") == before


# --- 🔥 DELETE /tasks/<id> ---
def test_delete_task_removes_from_db_and_json(client, paths, db_rows):
    _, export_path = paths
    client.post("/tasks", json={"title": "Залишити"})
    client.post("/tasks", json={"title": "Видалити"})
    assert len(read_json(export_path)) == 2

    response = client.delete("/tasks/2")

    assert response.status_code == 200
    assert response.get_json() == {"deleted": 2}
    assert db_rows() == [(1, "Залишити")]                               # SQLite
    assert load_exported_tasks(export_path) == [{"id": 1, "title": "Залишити"}]  # JSON
    assert client.get("/tasks").get_json() == [{"id": 1, "title": "Залишити"}]   # HTTP


def test_delete_last_task_leaves_empty_export(client, paths, db_rows):
    _, export_path = paths
    client.post("/tasks", json={"title": "Одне"})

    assert client.delete("/tasks/1").status_code == 200

    assert db_rows() == []
    assert load_exported_tasks(export_path) == []


@pytest.mark.parametrize("task_id", [99, 0], ids=["missing", "zero"])
def test_delete_missing_task_404(client, paths, db_rows, task_id):
    _, export_path = paths
    client.post("/tasks", json={"title": "Є"})
    before = export_path.read_text(encoding="utf-8")

    response = client.delete(f"/tasks/{task_id}")

    assert response.status_code == 404
    assert "не знайдено" in response.get_json()["error"]
    assert db_rows() == [(1, "Є")]
    assert export_path.read_text(encoding="utf-8") == before


def test_delete_twice(client):
    client.post("/tasks", json={"title": "Раз"})
    assert client.delete("/tasks/1").status_code == 200
    assert client.delete("/tasks/1").status_code == 404


@pytest.mark.parametrize("path", ["/tasks/abc", "/tasks/-1"], ids=["text-id", "negative-id"])
def test_delete_invalid_id_not_routed(client, path):
    """<int:task_id> приймає лише невід'ємні цілі: інше не потрапляє в маршрут."""
    assert client.delete(path).status_code == 404


# --- повний сценарій з перевіркою після кожного кроку (як у матеріалах групи) ---
def test_full_scenario(client, paths, db_rows):
    _, export_path = paths

    # 1. порожній стан
    assert client.get("/tasks").get_json() == []
    assert not export_path.exists()

    # 2. створення трьох завдань
    for title in ["Купити хліб", "Зробити лабу", "Здати звіт"]:
        assert client.post("/tasks", json={"title": title}).status_code == 201
    assert [t for _, t in db_rows()] == ["Купити хліб", "Зробити лабу", "Здати звіт"]
    assert len(load_exported_tasks(export_path)) == 3

    # 3. помилковий запит нічого не ламає
    assert client.post("/tasks", json={"title": ""}).status_code == 400
    assert len(db_rows()) == 3

    # 4. видалення середнього
    assert client.delete("/tasks/2").status_code == 200
    expected = [{"id": 1, "title": "Купити хліб"}, {"id": 3, "title": "Здати звіт"}]
    assert client.get("/tasks").get_json() == expected
    assert db_rows() == [(1, "Купити хліб"), (3, "Здати звіт")]
    assert load_exported_tasks(export_path) == expected


# --- прийоми з матеріалів групи 2025_kn31_oop: indirect=True + request.param, capsys ---
@pytest.fixture
def client_with_tasks(request, client):
    """Клієнт з наперед створеними завданнями; назви беруться з request.param (indirect).

    Без параметризації (request.param відсутній) — порожня база.
    """
    titles = getattr(request, "param", [])
    for title in titles:
        assert client.post("/tasks", json={"title": title}).status_code == 201
    return client, titles


@pytest.mark.parametrize(
    "client_with_tasks",
    [[], ["Одне"], ["Перше", "Друге", "Третє"]],
    indirect=True,
    ids=["none", "one", "three"],
)
def test_prefilled_tasks_match_in_all_layers(client_with_tasks, paths, db_rows):
    client, titles = client_with_tasks
    _, export_path = paths
    expected = [{"id": number, "title": title} for number, title in enumerate(titles, start=1)]

    assert client.get("/tasks").get_json() == expected                      # HTTP
    assert db_rows() == [(task["id"], task["title"]) for task in expected]  # SQLite
    if titles:
        assert load_exported_tasks(export_path) == expected                 # JSON-файл
    else:
        assert not export_path.exists()  # без жодного POST експорт не створюється


@pytest.mark.parametrize("client_with_tasks", [["А", "Б", "В"]], indirect=True, ids=["three"])
def test_delete_middle_of_prefilled(client_with_tasks, paths, db_rows):
    client, _ = client_with_tasks
    _, export_path = paths

    assert client.delete("/tasks/2").status_code == 200

    assert db_rows() == [(1, "А"), (3, "В")]
    assert load_exported_tasks(export_path) == [{"id": 1, "title": "А"}, {"id": 3, "title": "В"}]


def test_requests_print_nothing(client, capsys):
    """API нічого не друкує в stdout/stderr: ні налагоджувальних print, ні повідомлень.

    Обмеження: traceback помилок 500 Flask пише через logging, а не в stderr,
    тож capsys його не бачить (logs/11_capsys_vs_logging_probe.txt).
    """
    client.post("/tasks", json={"title": "Тихо"})
    client.post("/tasks", json={"title": 123})
    client.post("/tasks", data="{bad json", content_type="application/json")
    client.get("/tasks")
    client.delete("/tasks/1")
    client.delete("/tasks/99")

    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""
