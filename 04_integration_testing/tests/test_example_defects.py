"""Відомі дефекти ОРИГІНАЛЬНОГО прикладу it_college, зафіксовані через xfail.

xfail(strict=True): тест описує ПРАВИЛЬНУ поведінку і має впасти, доки дефект є.
Якщо дефект у прикладі колись виправлять, тест стане XPASS і strict=True перетворить це
на помилку — сигнал прибрати позначку. Наш app.py ці дефекти виправляє (тести поруч).
Приклад — дослівна копія: example_it_college/app.py (logs/12_example_copy_diff.txt).
"""
import importlib.util
import sys
import subprocess
from pathlib import Path

import pytest

import app as our_app

pytestmark = pytest.mark.integration

EXAMPLE_APP = Path(__file__).resolve().parents[1] / "example_it_college" / "app.py"

# sqlite3 попереджає про незакрите з'єднання (ResourceWarning) лише з Python 3.13.
# На 3.12 витік не видно, тож перевірка з'єднань там нічого не доводить
# (logs/14_resource_warning_by_python_version.txt).
needs_sqlite_resource_warning = pytest.mark.skipif(
    sys.version_info < (3, 13),
    reason="sqlite3 видає ResourceWarning про незакрите з'єднання лише з Python 3.13",
)


@pytest.fixture
def example():
    """Модуль оригінального прикладу, завантажений з файлу (ім'я app зайняте нашим застосунком)."""
    spec = importlib.util.spec_from_file_location("example_it_college_app", EXAMPLE_APP)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PROBE_HEADER = """
import importlib.util
import pathlib

spec = importlib.util.spec_from_file_location("probe_app", {module_path!r})
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
db_path, export_path = pathlib.Path({db_path!r}), pathlib.Path({export_path!r})
"""


def run_probe(create_app, paths, body: str) -> str:
    """Виконує код із застосунком у дочірньому процесі й повертає його stdout.

    Незакриті з'єднання прикладу лишаються в дочірньому процесі й не потрапляють
    у pytest. Файли БД і JSON пишуться в tmp_path тесту, тож pytest їх прибирає.
    """
    db_path, export_path = paths
    header = PROBE_HEADER.format(
        module_path=str(Path(create_app.__code__.co_filename).resolve()),
        db_path=str(db_path),
        export_path=str(export_path),
    )
    result = subprocess.run(
        [sys.executable, "-c", header + body],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def leaked_connections(create_app, paths) -> int:
    """Скільки ResourceWarning «unclosed database» дає створення застосунку і один POST."""
    return int(run_probe(create_app, paths, """
import gc
import warnings

with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    application = module.create_app(db_path, export_path)
    client = application.test_client()
    client.post("/tasks", json={"title": "Перевірка"})
    del client, application
    gc.collect()
print(sum(issubclass(item.category, ResourceWarning) for item in caught))
"""))


def example_status(create_app, paths, body) -> int:
    """HTTP-код POST /tasks із заданим тілом."""
    return int(run_probe(create_app, paths, f"""
client = module.create_app(db_path, export_path).test_client()
print(client.post("/tasks", json={body!r}).status_code)
"""))


def example_delete_status(create_app, paths) -> int:
    """Створює завдання, видаляє його і повертає HTTP-код DELETE."""
    return int(run_probe(create_app, paths, """
client = module.create_app(db_path, export_path).test_client()
client.post("/tasks", json={"title": "Видалити"})
print(client.delete("/tasks/1").status_code)
"""))


# Приклад лишає з'єднання відкритими: без цього фільтра наш error::ResourceWarning
# зробив би з xfail-тесту помилку (ERROR), а не очікуване падіння.
@pytest.mark.filterwarnings("ignore::ResourceWarning")
@pytest.mark.filterwarnings("ignore::pytest.PytestUnraisableExceptionWarning")
@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Дефект прикладу: data.get('title', '').strip() не перевіряє типи, "
           "тому число в title або JSON-список дають 500 замість 400 "
           "(logs/04_example_probe_bad_requests.txt)",
)
@pytest.mark.parametrize("body", [{"title": 123}, ["title"]], ids=["title-int", "json-list"])
def test_example_rejects_wrong_types_with_400(example, paths, body):
    assert example_status(example.create_app, paths, body) == 400


@needs_sqlite_resource_warning
@pytest.mark.filterwarnings("ignore::ResourceWarning")
@pytest.mark.filterwarnings("ignore::pytest.PytestUnraisableExceptionWarning")
@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Дефект прикладу: `with sqlite3.connect()` лише фіксує транзакцію, "
           "але не закриває з'єднання — ResourceWarning: unclosed database "
           "(logs/02_example_resource_warning.txt, logs/05_resource_warning_detector.txt)",
)
def test_example_closes_connections(example, paths):
    assert leaked_connections(example.create_app, paths) == 0


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Дефект прикладу: маршрут DELETE /tasks/<id> відсутній, тому видалення "
           "існуючого завдання повертає 404 замість 200 "
           "(logs/04_example_probe_bad_requests.txt)",
)
def test_example_deletes_existing_task(example, paths):
    assert example_delete_status(example.create_app, paths) == 200


@needs_sqlite_resource_warning
def test_our_app_closes_connections(paths):
    """Контроль тієї самої перевірки на нашому застосунку: витоків немає."""
    assert leaked_connections(our_app.create_app, paths) == 0
