# Звіт до лабораторної роботи №3
## Тема: Покриття коду (coverage.py, pytest-cov)
**Предмет:** Тестування ПС та К
**Виконав:** Неофіт Ігор, група КН-310

### Мета роботи
Навчитися вимірювати покриття рядків і розгалужень через `coverage.py` і `pytest-cov`, за звітом знаходити неперевірений код і дописувати тести, налаштовувати `.coveragerc`, поріг і `pragma: no cover`, робити HTML- і XML-звіти.

Завдання: [it_college/notes/07_testing/03_coverage](https://github.com/BobasB/it_college/tree/main/notes/07_testing/03_coverage), матеріали групи [2025_kn31_oop/testing/3_lab/cov](https://github.com/BobasB/2025_kn31_oop/tree/main/testing/3_lab/cov).

Основа — код і 67 тестів з роботи №2. У `tests_unittest/` лежать тести `unittest` з роботи №1 (26).

---
### Виконання роботи

#### 1. Встановлення і команди
```bash
pip install -r requirements.txt     # pytest, coverage, pytest-cov
coverage erase && coverage run -m pytest && coverage report -m
pytest --cov --cov-branch --cov-report=term-missing --cov-fail-under=90
```

#### 2. Покриття ДО змін
Перший запуск з `--cov=.` (`logs/01_before_cov_dot_lines.txt`) дав 64%, але в звіт потрапили самі тести:
```text
tests/test_io.py                       55      0   100%
tests_unittest/test_figure.py          61     61     0%   1-91
validators.py                          34     10    71%   7-8, 13-15, 20, 30, 33, 39, 57
-----------------------------------------------------------------
TOTAL                                 396    143    64%
```
Тому рахую тільки код програми, з розгалуженнями (`logs/03_before_fail_under_90.txt`):
```text
TOTAL              79     10     24      4    84%
FAIL Required test coverage of 90% not reached. Total coverage: 84.47%
67 passed in 0.20s
exit code: 1
```
![Покриття ДО](./screenshots/01_coverage_before.png "Покриття ДО")

Усі непокриті рядки були у `validators.py`:

| Рядки | Чому не виконувались |
|---|---|
| 7-8, 13-15, 20 | `check_positive_with_assert`, `create_name`, `divide` у роботі №2 не тестувались |
| 30 | не подавали не-рядок у `parse_positive_number` |
| 33 | не подавали порожній рядок |
| 39 | не подавали `inf`/`nan` |
| 57 | цикл `ask_until_valid` ніколи не вичерпував спроби |

Жовтим у HTML позначено частково покриті гілки, наприклад `29 ↛ 30`:

![HTML-звіт ДО: validators.py](./screenshots/02_htmlcov_before_validators.png "validators.py до змін")

#### 3. `.coveragerc` (⭐ `source` охоплює код, тестів у звіті немає)
```ini
[run]
source = .
branch = True
omit =
    tests/*
    tests_unittest/*
    demo_no_assert/*
    */__init__.py
    .venv/*

[report]
show_missing = True
skip_empty = True
fail_under = 90
precision = 2
```
З цими налаштуваннями тести зникли зі звіту, а число те саме (`logs/04_coveragerc_same_tests.txt`):
```text
validators.py      34     10     12      4  65.22%   7-8, 13-15, 20, 30, 33, 39, 57
------------------------------------------------------------
TOTAL              79     10     24      4  84.47%
Coverage failure: total of 84.47 is less than fail-under=90.00
```

#### 4. Нові тести за звітом
`tests/test_validators.py` (29 тестів) закриває кожен рядок з таблиці:
```python
@pytest.mark.parametrize("value", [5, None, 2.5, b"5"])
def test_parse_not_a_string(value):  # рядок 30: if not isinstance(text, str) -> True
    with pytest.raises(TypeError, match="рядок"):
        validators.parse_positive_number(value)

@pytest.mark.parametrize("text", ["inf", "-inf", "nan", "1e400"])
def test_parse_not_finite(text):  # рядок 39: if not math.isfinite(number) -> True
    with pytest.raises(ValueError, match="скінченним"):
        validators.parse_positive_number(text)
```
Результат (`logs/06_after_pytest.txt`):
```text
96 passed in 0.18s
validators.py      34      0     12      0  100.00%
-------------------------------------------------------------
TOTAL              79      0     24      0  100.00%
```

#### 5. Розгалуження (⭐ тести для квадрата, прямокутника і трикутника)
У моєму `Figure` `get_angles` — це словник без `if`, тому розгалуження я показав на копії `app.py` з прикладу (`logs/16_example_branches_triangle_vs_all.txt`):
```text
$ coverage erase && coverage run -m pytest -q test_triangle_only.py && coverage report -m
app.py      14      2      4      2    78%   13, 16
$ coverage erase && coverage run -m pytest -q test_all_figures.py && coverage report -m
app.py      14      1      4      1    89%   16
```
- Лише трикутник: пропущено рядок 13 (`return 4` для квадрата і прямокутника) і 16.
- Усі три фігури: лишився рядок 16 (`return 0` для невідомого типу), до нього через конструктор не дістатися.

#### 6. Окремі запуски `unittest` і `pytest`
Перед кожним заміром `coverage erase` (`logs/12_after_unittest_vs_pytest.txt`):

| Набір | cli.py | figure.py | storage.py | validators.py | TOTAL |
|---|---|---|---|---|---|
| unittest (26 тестів) | 0.00% | 93.33% | 0.00% | 100% | **62.18%** |
| pytest (102 тести) | 100% | 100% | 100% | 100% | **100.00%** |

Набори доповнюють один одного: `unittest` з роботи №1 добре покривав `validators.py`, а `storage.py` взагалі не імпортував. Без `coverage erase` (`coverage run -a`) дані додаються в той самий файл, і порівняти набори вже не можна.

#### 7. `pragma: no cover` (⭐ точка входу, 🔥 обґрунтування)
Для цього пункту додав `cli.py` з `main(argv)` і точкою входу:
```python
if __name__ == "__main__":
    sys.exit(main())
```

| Стан | `cli.py` | TOTAL |
|---|---|---|
| `cli.py` без тестів | 0.00% | 83.74% |
| `tests/test_cli.py` (6 тестів), без pragma | 90.00%, Missing 22 | 98.37% |
| з `# pragma: no cover` | 100.00% | 100.00% |

![HTML: cli.py, 2 рядки виключено](./screenshots/05_htmlcov_cli_pragma.png "pragma: no cover")

Виключення коректне: уся логіка (аргументи, коди повернення, повідомлення) є в `main()` і перевіряється тестами напряму, а виключено тільки виклик `sys.exit(main())`. Вручну `python cli.py` повертає ті самі коди 0, 2 і 1 (`logs/07_cli_manual_run.txt`). У `figure.py`, `storage.py` і `validators.py` pragma немає, там 100% дали тести.

#### 8. Поріг 90% (🔥)
`logs/13_after_fail_under_90.txt`:
```text
TOTAL              93      0     26      0  100.00%
Required test coverage of 90% reached. Total coverage: 100.00%
============================= 102 passed in 0.24s ==============================
exit code: 0
```
![Покриття ПІСЛЯ, поріг 90%](./screenshots/03_coverage_after_fail_under.png "Покриття ПІСЛЯ")

#### 9. HTML і XML (⭐ для кого кожен формат)
```text
$ coverage html
Wrote HTML report to htmlcov/index.html
$ coverage xml
Wrote XML report to coverage.xml
```
![htmlcov/index.html](./screenshots/04_htmlcov_index_after.png "htmlcov/index.html")

- **HTML** — для людей: код підсвічено зеленим, червоним і жовтим, видно, які тести дописати.
- **XML** (Cobertura) — для програм: CI, Codecov, SonarQube.

`.coverage`, `htmlcov/` і `coverage.xml` додав у `.gitignore`.

#### 10. Покриття в CI (🔥)
`.github/workflows/coverage.yml` запускає ту саму команду з порогом:
```yaml
      - name: Тести з покриттям і порогом 90%
        run: pytest --cov --cov-branch --cov-report=term-missing --cov-report=xml --cov-fail-under=90
```
Якщо покриття менше 90%, pytest повертає ненульовий код, і запуск стає червоним (як у заміру ДО, `exit code: 1`). На GitHub workflow запуститься після push.

#### 11. Чого coverage не доводить
```python
def test_get_angles_no_assert():
    for figure_type in Figure.FIGURES:
        Figure(figure_type, 1).get_angles()   # результат ігнорується

@pytest.mark.parametrize(("figure_type", "expected"), [("квадрат", 4), ("прямокутник", 4), ("трикутник", 3)])
def test_get_angles_with_assert(figure_type, expected):
    assert Figure(figure_type, 1).get_angles() == expected
```
На копії з помилкою `"трикутник": 4` (`logs/11_no_assert_demo.txt`):
```text
$ pytest demo_no_assert/test_no_assert.py --cov=figure --cov-branch --cov-report=term-missing --cov-fail-under=0
figure.py      24      7      6      3  66.67%   17, 19, 21, 27, 31, 38-39
1 passed in 0.02s
$ pytest demo_no_assert/test_with_assert.py --cov=figure --cov-branch --cov-report=term-missing --cov-fail-under=0
E   AssertionError: assert 4 == 3
figure.py      24      7      6      3  66.67%   17, 19, 21, 27, 31, 38-39
1 failed, 2 passed in 0.03s
```
![Демо без assert і розгалуження прикладу](./screenshots/06_no_assert_and_branches_demo.png "Демо без assert і розгалуження")

Покриття однакове, але помилку ловить лише тест з `assert`. 100% line coverage не означає, що помилок немає: результат може не перевірятись, рядок може виконатися на «зручних» даних, а відсутній код coverage не бачить.

#### 12. Покриття рядків і розгалужень
Line coverage показує, чи виконався рядок. Branch coverage показує, чи пройдено обидва напрямки кожного `if` і циклу. Наприклад, у `validators.py` ДО за рядками було 71%, а з гілками 65.22%, бо рядки 29, 32 і 38 виконувались, але завжди в один бік.

#### Результати
| Замір | Тестів | Покриття | Поріг 90% |
|---|---|---|---|
| ДО (код і тести з 02_pytest) | 67 | 84.47% | не пройдено |
| після тестів для `validators.py` | 96 | 100.00% | пройдено |
| + `cli.py` без тестів | 96 | 83.74% | не пройдено |
| + `test_cli.py`, без pragma | 102 | 98.37% | пройдено |
| **Фінал** (+ pragma) | **102** | **100.00%** | **пройдено** |

---
### Висновок
- **Що зроблено:** зафіксував покриття ДО (84.47%), за звітом дописав 29 тестів, налаштував `.coveragerc` з порогом 90%, отримав 100% рядків і гілок, виключив точку входу через `pragma`, зробив HTML і XML, додав workflow для CI.
- **Чи досягнуто мети:** так, `102 passed`, `100.00%`, поріг пройдено.
- **Нові знання:** `--cov=.` рахує ще й тести; `coverage erase` не дає змішати набори; branch coverage знаходить умови, перевірені лише в один бік; тест без `assert` дає той самий відсоток і пропускає помилку.
- **Чи вдалось відповісти на всі питання:** так: різниця між рядками й гілками, навіщо HTML і XML, чому використано `pragma`.
- **Чи вдалося виконати всі завдання:** так, усі ⭐ і 🔥. Workflow CI на GitHub запуститься після push.
- **Складності:** у моєму `Figure` немає `if` в `get_angles`, тому розгалуження показував на копії прикладу; перший замір з `--cov=.` дав неправильні 64%.
- **Feedback:** HTML-звіт наочний: одразу видно, які тести дописати.
- **Suggestions:** згадати в README, що `coverage report` з `fail_under` повертає код 2, а pytest-cov — 1.
