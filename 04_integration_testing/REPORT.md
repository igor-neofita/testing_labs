# Звіт до лабораторної роботи №4
## Тема: Інтеграційне тестування (Flask + SQLite + JSON-файл)
**Предмет:** Тестування ПС та К
**Виконав:** Неофіт Ігор, група КН-310

### Мета роботи
Навчитися писати інтеграційні тести, які перевіряють спільну роботу HTTP-маршруту Flask, бази SQLite і JSON-файлу, з окремими тимчасовими ресурсами для кожного тесту і без моків.

Завдання: [it_college/notes/07_testing/04_integration_testing](https://github.com/BobasB/it_college/tree/main/notes/07_testing/04_integration_testing), матеріали групи [2025_kn31_oop/testing/4_lab](https://github.com/BobasB/2025_kn31_oop/tree/main/testing/4_lab).

Який лог підтверджує кожне твердження звіту: [logs/README.md](./logs/README.md).

---
### Виконання роботи
Код: `app.py` (на основі прикладу), тести в `tests/`, маркери в `pyproject.toml`.

#### 1. Підготовка і запуск
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt        # flask==3.1.3, pytest==9.2.0
pytest -v
pytest tests/test_api.py::test_create_task -v
```
Приклад з `it_college` дав `3 passed` (`logs/01_example_it_college.txt`). У ньому я знайшов три дефекти:
- `{"title": 123}` і `["title"]` дають 500 замість 400, бо `data.get("title", "").strip()` не перевіряє тип;
- `with sqlite3.connect(...)` не закриває з'єднання (`ResourceWarning: unclosed database`);
- маршруту `DELETE` немає, тому `DELETE /tasks/1` дає 404.

`logs/04_example_probe_bad_requests.txt`:
```text
{} (без title)     -> 400
{"title": 123}     -> 500
["title"]          -> 500
DELETE /tasks/1    -> 404
```
У своєму `app.py` закриваю з'єднання через `closing`, перевіряю тип `title` у `validate_title` і додав `DELETE`.

Кожен тест працює з власними `tasks.db` і `tasks.json` у `tmp_path`:
```python
@pytest.fixture
def paths(tmp_path):
    """Шляхи до тестових ресурсів; робоча БД користувача ніколи не використовується."""
    return tmp_path / "tasks.db", tmp_path / "tasks.json"
```
У `pyproject.toml` `filterwarnings = ["error::ResourceWarning", ...]` робить незакрите з'єднання помилкою тесту, а `tmp_path_retention_policy = "none"` прибирає тимчасові папки. Після тестів не лишається жодного `.db` чи `tasks.json` (`logs/06_no_leftovers.txt`):
```text
$ find . -path ./.venv -prune -o \( -name "*.db" -o -name "tasks.json" \) -print | wc -l
0
$ find /tmp/pytest-of-ilchik -name "tasks.*" | wc -l
0
```
![Немає залишків після тестів](./screenshots/03_no_leftovers.png "Після тестів не лишається тестових даних")

#### 2. Тестування файлів (⭐ порожній список і пошкоджений JSON)
Компоненти: SQLite → `export_tasks` → JSON-файл → `load_exported_tasks`.
```python
def test_export_empty_database(db_path, paths):              # ⭐ порожній список
    _, export_path = paths
    assert export_tasks(db_path, export_path) == 0
    assert export_path.read_text(encoding="utf-8") == "[]"
    assert load_exported_tasks(export_path) == []

@pytest.mark.parametrize("content", ['[{"id": 1, "title": "Обрізано', "", "not json", "{,}"],
                         ids=["truncated", "empty-file", "text", "bad-syntax"])
def test_load_corrupted_json(paths, content):                # ⭐ пошкоджений JSON
    _, export_path = paths
    export_path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError, match="Пошкоджений JSON"):
        load_exported_tasks(export_path)
```
Ще є тести на JSON неправильної структури, відсутній файл і кирилицю у файлі.

#### 3. Тестування бази даних (⭐ порядок двох завдань)
Компоненти: HTTP (POST) → `create_task` → SQLite. Таблицю читаю напряму SQL-запитом (`db_rows`), а не через відповідь застосунку.
```python
def test_two_tasks_order_in_database(client, db_rows):       # ⭐
    client.post("/tasks", json={"title": "Перше завдання"})
    client.post("/tasks", json={"title": "Друге завдання"})

    assert db_rows() == [(1, "Перше завдання"), (2, "Друге завдання")]
```
Інші тести: структура таблиці, повторний `create_app` не стирає дані, id видаленого запису не повторюється, SQL-символи в назві зберігаються як текст.

#### 4. Тестування вебзастосунку (⭐ POST без title, 🔥 DELETE)
Компоненти: HTTP → маршрут → SQLite → JSON-файл. Перевіряю всі три:
```python
def test_create_task(client, paths, db_rows):
    _, export_path = paths

    response = client.post("/tasks", json={"title": "Вивчити pytest"})

    assert response.status_code == 201                                      # HTTP
    assert response.get_json() == {"id": 1, "title": "Вивчити pytest"}
    assert db_rows() == [(1, "Вивчити pytest")]                             # SQLite
    assert read_json(export_path) == [{"id": 1, "title": "Вивчити pytest"}]  # JSON-файл
```
Неправильні запити (без `title`, порожній, число, список, не JSON) дають 400, і в базі та файлі нічого не з'являється:
```python
    response = client.post("/tasks", **kwargs)
    assert response.status_code == 400
    assert "error" in response.get_json()
    assert db_rows() == []               # у базі нічого не з'явилось
    assert not export_path.exists()      # JSON-файл не створено
```
🔥 Маршрут `DELETE /tasks/<int:task_id>` і тест:
```python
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
```
Неіснуючий id дає 404, і база з файлом не змінюються. `test_full_scenario` проходить POST → помилковий POST → DELETE і після кожного кроку перевіряє HTTP, SQLite і JSON.

#### 5. Юніт-тест та інтеграційний тест
- Юніт-тест перевіряє одну функцію: у мене `validate_title` без БД і файлів (11 тестів, маркер `unit`).
- Інтеграційний перевіряє кілька компонентів разом: Flask + SQLite + файл (50 тестів, маркер `integration`).
- Системний тест перевіряв би запущений сервер, як користувач; у цій роботі його немає.

`logs/08_markers.txt`:
```text
$ pytest -m unit -v
collecting ... collected 61 items / 50 deselected / 11 selected
====================== 11 passed, 50 deselected in 0.02s =======================

$ pytest -m integration -q
46 passed, 11 deselected, 4 xfailed in 0.89s
```
![Вибірковий запуск за маркерами](./screenshots/02_markers_selective_run.png "pytest -m unit / integration")

#### 6. Матеріали групи 2025_kn31_oop
| У матеріалах групи | Де в нашій роботі |
|---|---|
| SQLite у `tmp_path` для кожного тесту | fixture `paths` у `tests/conftest.py` |
| багатокроковий сценарій з перевіркою після кожного кроку | `test_full_scenario` |
| `parametrize` для правильних і неправильних даних | `test_create_task_bad_request`, `test_load_corrupted_json` |
| `indirect=True` + `request.param` | fixture `client_with_tasks` у `tests/test_api.py` |
| `@pytest.mark.xfail` для відомого дефекту | `tests/test_example_defects.py` |
| `capsys` | `test_requests_print_nothing` у `tests/test_api.py` |

xfail-тести описують правильну поведінку і запускаються на оригінальному прикладі (`example_it_college/app.py`), тому падають, доки дефект є: 500 замість 400 (2 випадки), незакриті з'єднання і відсутній `DELETE`. Вони мають `strict=True`: якщо дефект виправити, тест дасть `XPASS(strict)` (`logs/13_xfail_strict_demo.txt`).

![Дефекти прикладу](./screenshots/04_example_defects.png "Дефекти прикладу it_college")

#### Результати
`logs/07_pytest_v.txt`:
```text
collecting ... collected 61 items
======================== 57 passed, 4 xfailed in 0.91s =========================
```
![pytest -v: 57 passed, 4 xfailed](./screenshots/01_pytest_v_all_passed.png "pytest -v")

| Файл | Тестів | Маркер | Компоненти |
|---|---|---|---|
| `test_unit.py` | 11 | `unit` | `validate_title` |
| `test_files.py` | 13 | `integration` | SQLite → JSON-файл |
| `test_db.py` | 7 | `integration` | HTTP → SQLite |
| `test_api.py` | 25 | `integration` | HTTP → SQLite → JSON-файл |
| `test_example_defects.py` | 5 | `integration` | приклад it_college (4 xfail) |
| **Разом** | **61** | | **57 passed, 4 xfailed** |

---
### Висновок
- **Що зроблено:** написав Flask-застосунок із закриттям з'єднань, перевіркою `title` і маршрутом `DELETE`, 50 інтеграційних і 11 юніт-тестів з маркерами; кожен тест має свою тимчасову БД і файл, моків немає.
- **Чи досягнуто мети:** так, `57 passed, 4 xfailed`.
- **Нові знання:** інтеграційний тест має перевіряти стан бази й файлу, а не лише відповідь; `with sqlite3.connect()` не закриває з'єднання; pytest за замовчуванням лишає тимчасові папки трьох останніх запусків; `xfail(strict=True)` фіксує відомий дефект.
- **Чи вдалось відповісти на всі питання:** так, для кожного тесту описано компоненти й показано перевірки HTTP, SQLite і JSON.
- **Чи вдалося виконати всі завдання:** так, усі ⭐ і 🔥.
- **Складності:** на Python 3.12 sqlite3 не попереджає про незакриті з'єднання, тож тест на витік з'єднань там пропускаю через `skipif`; `capsys` не бачить traceback Flask, бо той іде через `logging`.
- **Feedback:** робота добре показує різницю між юніт- та інтеграційним тестом.
- **Suggestions:** у прикладі it_college закривати з'єднання і перевіряти тип `title`, зараз `{"title": 123}` дає 500.
