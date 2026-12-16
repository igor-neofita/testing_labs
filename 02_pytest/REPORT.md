# Звіт до лабораторної роботи №2
## Тема: Тестування з бібліотекою pytest
**Предмет:** Тестування ПС та К
**Виконав:** Неофіт Ігор, група КН-310

### Мета роботи
Навчитися писати тести як звичайні функції pytest, перевіряти винятки через `pytest.raises`, використовувати параметризацію, fixtures, вбудовані fixtures `tmp_path`, `capsys`, `monkeypatch`, `pytest.approx` і маркери.

Завдання: [it_college/notes/07_testing/02_pytest](https://github.com/BobasB/it_college/tree/main/notes/07_testing/02_pytest), матеріали групи [2025_kn31_oop/testing/2_lab](https://github.com/BobasB/2025_kn31_oop/tree/main/testing/2_lab).

---
### Виконання роботи
Код: `figure.py` (з роботи №1, додано `describe()`), `storage.py`, `validators.py`; тести в `tests/`, налаштування в `pyproject.toml`.

#### 1. Встановлення
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt   # pytest==9.2.0
```
```text
$ pytest --version
pytest 9.2.0
```

#### 2. Основи
```python
@pytest.mark.unit
def test_triangle_type():
    triangle = Figure("трикутник", 4)
    assert triangle.type == "трикутник"

def test_invalid_figure_message():
    # match перевіряє текст повідомлення (регулярний вираз)
    with pytest.raises(ValueError, match="Невідомий тип фігури: 'коло'"):
        Figure("коло", 1)
```
У моєму `Figure` неправильні дані дають `ValueError`, тому замість `pytest.raises(AssertionError)` з README перевіряю `ValueError`. Один тест (`logs/pytest_single_test.txt`):
```text
tests/test_basics.py::test_triangle_type PASSED                          [100%]

============================== 1 passed in 0.01s ===============================
```
Приклад з `it_college`: `pytest -v` дав `6 passed` (`logs/example_output.txt`).

#### 3. Параметризація (⭐ всі дозволені фігури, 🔥 кожен неправильний тип і довжина)
```python
@pytest.mark.parametrize("figure_type", Figure.FIGURES)
def test_allowed_figure(figure_type):
    assert Figure(figure_type, 1).type == figure_type

@pytest.mark.parametrize("figure_type", ["коло", "", "Квадрат", "square", " квадрат", "ромб"])
def test_invalid_figure_type(figure_type):
    with pytest.raises(ValueError):
        Figure(figure_type, 1)

@pytest.mark.parametrize("length", [0, 0.0, -0.001, -1, -100])
def test_invalid_length_value(length):
    with pytest.raises(ValueError):
        Figure("квадрат", length)

@pytest.mark.parametrize("length", ["5", None, True, False, [5]],
                         ids=["str", "None", "True", "False", "list"])
def test_invalid_length_type(length):
    with pytest.raises(TypeError):
        Figure("квадрат", length)
```
Кожне значення стає окремим тестом, наприклад `test_invalid_figure_type['коло']`. pytest показував кирилицю в ID як `\uXXXX`, тому в `conftest.py` я додав хук `pytest_make_parametrize_id`, і ID стали читабельними.

#### 4. Fixtures (⭐ фігура з довжиною 10, ⭐ `scope="module"` у двох тестах)
```python
@pytest.fixture
def length():
    return 10

@pytest.fixture
def square(length):              # fixture залежить від іншої fixture
    return Figure("квадрат", length)

@pytest.fixture(scope="module")
def allowed_figures():
    CREATED["allowed_figures"] += 1      # лічильник створень
    return tuple(Figure.FIGURES)         # tuple — незмінний, тести не зіпсують спільні дані
```
- `test_square_fixture_type`, `test_square_fixture_length`, `test_square_fixture_angles` перевіряють тип, довжину 10 і 4 кути.
- `test_module_fixture_first` і `test_module_fixture_second` беруть `allowed_figures` і перевіряють, що вона створена один раз. `pytest --setup-show` (`logs/pytest_setup_show.txt`):
```text
    SETUP    M allowed_figures
        tests/test_fixtures.py::test_module_fixture_first (fixtures used: allowed_figures, fixed_units, monkeypatch) .
        tests/test_fixtures.py::test_module_fixture_second (fixtures used: allowed_figures, fixed_units, monkeypatch) .
    TEARDOWN M allowed_figures
```
Ще є fixture з `yield` (файл створюється до тесту й видаляється після), `autouse`-fixture в `conftest.py` і перевизначення fixture через `parametrize`. Кожен тест проходить і окремо: `Підсумок: 77/77 passed, 0 failed` (`logs/isolated_runs.txt`).

#### 5. Вбудовані fixtures `tmp_path`, `capsys`, `monkeypatch`
```python
def test_save_and_load(tmp_path, figures):
    path = tmp_path / "figures.txt"
    assert save_figures(figures, path) == 3
    loaded = load_figures(path)
    assert [(f.type, f.length) for f in loaded] == [("квадрат", 5), ("трикутник", 2.5), ("прямокутник", 1)]

def test_units_from_environment(monkeypatch):
    monkeypatch.setenv("FIGURE_UNITS", "мм")
    assert Figure("квадрат", 7).describe() == "квадрат: сторона 7 мм, кутів 4"
```
`capsys` перевіряє, що `print_figures` друкує, а `monkeypatch` підміняє `input()` замість `mock.patch` з роботи №1.

#### 6. Маркери (⭐ `unit` на двох тестах)
Маркери зареєстровано в `pyproject.toml` з `--strict-markers`. `unit` стоїть на `test_triangle_type` і `test_square_angles` (`logs/pytest_markers.txt`):
```text
$ pytest -m unit -v
tests/test_basics.py::test_triangle_type PASSED                          [ 50%]
tests/test_basics.py::test_square_angles PASSED                          [100%]

======================= 2 passed, 75 deselected in 0.03s =======================

$ pytest -m "figure and not slow" -q
33 passed, 44 deselected in 0.03s

$ pytest -m "io or fixtures" -q
26 passed, 51 deselected in 0.03s
```

#### 7. 🔥 Навмисно зламаний тест: `pytest -x --tb=short`
У `tests/test_basics.py` (рядок 15) тимчасово замінив `== 4` на `== 3` (`logs/pytest_broken_x_tb_short.txt`):
```text
collected 77 items

tests/test_approx.py ..........                                          [ 12%]
tests/test_basics.py .F

=================================== FAILURES ===================================
______________________________ test_square_angles ______________________________
tests/test_basics.py:15: in test_square_angles
    assert Figure("квадрат", 1).get_angles() == 3  # НАВМИСНО ЗЛАМАНО
    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   AssertionError: assert 4 == 3
E    +  where 4 = get_angles()
=========================== short test summary info ============================
FAILED tests/test_basics.py::test_square_angles - AssertionError: assert 4 == 3
!!!!!!!!!!!!!!!!!!!!!!!!!! stopping after 1 failures !!!!!!!!!!!!!!!!!!!!!!!!!!!
========================= 1 failed, 11 passed in 0.04s =========================
```
![pytest -x --tb=short](./screenshots/02_broken_test_x_tb_short.png "Навмисно зламаний тест")

- `-x` зупинив запуск після першої помилки: з 77 тестів виконано лише 12, тому `1 failed, 11 passed`.
- `--tb=short` показав тільки файл, рядок і вираз.
- pytest показав значення: код повертає 4, а тест очікує 3, тобто помилка в тесті.

Після цього повернув `== 4`.

#### 8. `unittest.TestCase` проти функції pytest
| | `unittest.TestCase` | pytest |
|---|---|---|
| Оформлення | клас і методи | звичайна функція `test_...` |
| Перевірки | `self.assertEqual`, `assertRaises` | звичайний `assert`, `pytest.raises` |
| Підготовка | `setUp`/`tearDown` | fixtures з `scope`, `yield`, `conftest.py` |
| Кілька наборів даних | `subTest` | `parametrize`, кожен набір — окремий тест |
| Підміна | `mock.patch` | `monkeypatch` |

pytest запускає і тести з роботи №1 (`logs/unittest_tests_via_pytest.txt`):
```text
42 passed, 61 subtests passed in 0.04s
```

#### 9. Матеріали групи 2025_kn31_oop
| У матеріалах групи | Де в нашій роботі |
|---|---|
| ланцюжки fixtures з `yield` | `tests/test_fixtures.py` |
| `scope="module"` проти `function` | `allowed_figures` у `tests/test_fixtures.py` |
| `autouse` у `conftest.py` | `fixed_units` у `tests/conftest.py` |
| `monkeypatch` | `tests/test_io.py` |
| маркери і вирази `-m "a or b"`, `-m "a and b"` | `pyproject.toml`, пункт 6 |
| `unittest.TestCase` через pytest | пункт 8 |
| `pytest.approx` | `tests/test_approx.py` |

#### Результати
```text
============================== 77 passed in 0.17s ==============================
```
![pytest -v: 77 passed](./screenshots/01_pytest_v_all_passed.png "pytest -v")

![Маркери та scope](./screenshots/03_markers_and_scope.png "Маркери та scope")

![Приклад і unittest через pytest](./screenshots/04_example_and_unittest_via_pytest.png "Приклад і тести роботи №1")

| Файл | Тестів |
|---|---|
| `test_approx.py` | 10 |
| `test_basics.py` | 7 |
| `test_figure_params.py` | 34 |
| `test_fixtures.py` | 12 |
| `test_io.py` | 14 |
| **Разом** | **77** |

---
### Висновок
- **Що зроблено:** встановив pytest 9.2.0 і написав 77 тестів: `assert`, `pytest.raises`, параметризація, fixtures, `tmp_path`, `capsys`, `monkeypatch`, `pytest.approx`, маркери; розібрав зламаний тест через `-x --tb=short`.
- **Чи досягнуто мети:** так, `77 passed`.
- **Нові знання:** fixtures зручніші за `setUp`, бо тест бере тільки потрібне; `parametrize` робить окремий тест для кожного значення; `pytest.approx` рахує допуск від очікуваного значення, тому для `1/3` шести знаків замало.
- **Чи вдалось відповісти на всі питання:** так, зокрема чим pytest відрізняється від `unittest` (таблиця в пункті 8).
- **Чи вдалося виконати всі завдання:** так, усі пункти ⭐ і 🔥.
- **Складності:** кирилиця в ID тестів; один тест спершу залежав від порядку запуску, і я його переписав; в `approx` я спершу помилився з точністю очікуваного значення.
- **Feedback:** pytest коротший і зручніший за `unittest`.
- **Suggestions:** згадати в README, що pytest показує кирилицю в ID як `\uXXXX`.
