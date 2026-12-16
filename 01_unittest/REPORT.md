# Звіт до лабораторної роботи №1
## Тема: Загальне тестування та юніт-тести (`unittest`)
**Предмет:** Тестування ПС та К
**Виконав:** Неофіт Ігор, група КН-310

### Мета роботи
Навчитися перевіряти вхідні дані через `assert` і `raise ValueError`, писати юніт-тести на `unittest` для правильних, неправильних і граничних значень, використовувати `setUp`/`tearDown`, `subTest` і `mock.patch`.

Завдання: [it_college/notes/07_testing/01_general_and_unittest](https://github.com/BobasB/it_college/tree/main/notes/07_testing/01_general_and_unittest), матеріали групи [2025_kn31_oop/testing/1_lab](https://github.com/BobasB/2025_kn31_oop/tree/main/testing/1_lab).

---
### Виконання роботи
Код: `figure.py`, `validators.py`, `text_utils.py`, `temperature.py`, `manual_check.py`; тести в `tests/`. Запуск:
```bash
python manual_check.py
python -m unittest discover -v
```

#### 1. Перевірка даних (⭐ власна перевірка числа)
```python
def parse_positive_number(text: str) -> float:
    if not isinstance(text, str):
        raise TypeError("Очікується рядок")
    cleaned = text.strip().replace(",", ".")
    if not cleaned:
        raise ValueError("Порожнє введення")
    try:
        number = float(cleaned)
    except ValueError:
        raise ValueError(f"'{text}' не є числом") from None
    if not math.isfinite(number):
        raise ValueError("Число має бути скінченним")
    if number <= 0:
        raise ValueError("Число має бути більшим за нуль")
    return number
```
Результат (`logs/manual_check_output.txt`):
```text
check_positive_with_assert(-1): AssertionError: Число має бути більшим за нуль!
create_name(''): ValueError: Ім'я не може бути порожнім
parse_positive_number('42'): 42.0
parse_positive_number('3,14'): 3.14
parse_positive_number('0'): ValueError: Число має бути більшим за нуль
parse_positive_number('abc'): ValueError: 'abc' не є числом
parse_positive_number(''): ValueError: Порожнє введення
parse_positive_number('inf'): ValueError: Число має бути скінченним
```
Правильне число повертається, на неправильне введення є `ValueError` з поясненням.

#### 2. Тестування функцій (⭐ голосні, 🔥 порожній рядок, цифри, українські літери)
`count_vowels` рахує голосні `a e i o u` і `а е є и і ї о у ю я` без урахування регістру, до неї 9 тестів:
```python
def test_empty_string(self):
    self.assertEqual(0, count_vowels(""))

def test_digits_only(self):
    self.assertEqual(0, count_vowels("1234567890"))

def test_ukrainian_letters(self):
    cases = {"привіт": 2, "Їжак": 2, "ЄВРОПА": 3, "юнь": 1, "аеєиіїоуюя": 10}
    for text, expected in cases.items():
        with self.subTest(text=text):
            self.assertEqual(expected, count_vowels(text))
```
Ще є тести для `count_symbols` і `divide` (зокрема `ZeroDivisionError` для `divide(1, 0)`).

#### 3. Приклад `Figure` (⭐ тест довжини, ⭐ `get_angles`, 🔥 нуль, від'ємна довжина, невідомий тип)
Тести оригінального прикладу пройшли: `Ran 4 tests ... OK` (`logs/example_output.txt`). У поточній версії прикладу тест довжини вже розкоментований і помилки в `get_figure_length` немає, тому помилки я шукав своїми тестами.

Я написав тести для `Figure` до зміни коду. Перший запуск (`logs/unittest_output_before_fix.txt`):
```text
Ran 42 tests in 0.006s
FAILED (failures=11, errors=3)
```
![Перший запуск: тести не пройшли](./screenshots/02_first_run_failed.png "Перший запуск")

| Тест | Причина | Виправлення |
|---|---|---|
| `test_get_angles` (ERROR) | методу `get_angles` немає | додав `get_angles()` |
| `test_zero_length`, `test_negative_length`, `test_unknown_figure_type` | оригінал робить `assert`, а не `ValueError` | `assert` замінив на `raise ValueError` |
| `test_length_wrong_type (length=True)` | `True > 0`, тож `bool` проходить як довжина 1 | окрема перевірка на `bool` → `TypeError` |
| `test_mixed_languages` | у тесті я помилково написав 4 голосні замість 5 | виправив сам тест |

`assert` не годиться для перевірки аргументів: з `python -O` він вимикається, і оригінальний клас приймає `Figure("квадрат", -5)` (`logs/assert_with_O_before_fix.txt`):
```text
квадрат -5
```
Виправлений `figure.py`:
```python
class Figure:
    ANGLES = {"квадрат": 4, "прямокутник": 4, "трикутник": 3}
    FIGURES = list(ANGLES)

    def __init__(self, figure_type: str, length: float) -> None:
        if figure_type not in self.ANGLES:
            raise ValueError(f"Невідомий тип фігури: {figure_type!r}")
        if isinstance(length, bool) or not isinstance(length, (int, float)):
            raise TypeError("Довжина має бути числом")
        if length <= 0:
            raise ValueError("Довжина має бути більшою за 0!")
        self.type = figure_type
        self.length = length
    ...
    def get_angles(self) -> int:
        return self.ANGLES[self.type]
```
Тести `Figure` (11 методів) перевіряють тип, довжину, кути для квадрата (4), прямокутника (4) і трикутника (3), граничну довжину `0.001`, нуль, від'ємні довжини, невідомі типи (`"коло"`, `""`, `"Квадрат"`, `"square"`) і нечислову довжину.

#### 4. Життєвий цикл тесту
```python
@classmethod
def setUpClass(cls) -> None:          # один раз перед усіма тестами класу
    cls.expected_angles = {"квадрат": 4, "прямокутник": 4, "трикутник": 3}
    cls.valid_lengths = (1, 5, 10, 10_000, 0.5)
    cls.invalid_lengths = (0, -1, -0.1, -100)
```
`setUp` перед кожним тестом створює новий `Figure("квадрат", 5)`, а `tearDown` його видаляє, тому тести не залежать один від одного.

#### 5. Розширені можливості (⭐ `subTest` для всіх типів, ⭐ функція з `input()` і `patch`)
```python
def test_all_figure_types_subtest(self):
    for figure_type in Figure.FIGURES:
        with self.subTest(figure_type=figure_type):
            figure = Figure(figure_type, 3)
            self.assertEqual(figure_type, figure.get_figure_type)
            self.assertEqual(3, figure.get_figure_length)
```
`subTest` показує, на якому саме значенні впав тест: на першому запуску `test_negative_length` дав окремі рядки для `length=0`, `-1`, `-0.1`, `-100`.

`patch` підміняє введення з клавіатури, а перевірка числа працює справжня:
```python
@patch("sys.stdout", new_callable=io.StringIO)
@patch("builtins.input", side_effect=["abc", "0", "3"])
def test_ask_until_valid_retries(self, mock_input, mock_stdout):
    self.assertEqual(3.0, ask_until_valid(attempts=3))
    self.assertEqual(3, mock_input.call_count)
    self.assertIn("не є числом", mock_stdout.getvalue())
```
З матеріалів групи додав `celsius_to_fahrenheit` з тестами: звичайний `assert` проти `self.assert*`, `subTest` і граничне значення `-273.15` → `-459.67` °F (`-273.16` дає `ValueError`).

#### Результати
```text
Ran 42 tests in 0.002s

OK
```
![Усі 42 тести пройшли](./screenshots/01_unittest_all_passed.png "python -m unittest discover -v")

![Ручна перевірка та тести прикладу](./screenshots/03_manual_check_and_example.png "manual_check.py і приклад it_college")

| Модуль тестів | Тестових методів |
|---|---|
| `test_figure.py` | 11 |
| `test_temperature.py` | 5 |
| `test_text_utils.py` | 11 |
| `test_validators.py` | 15 |
| **Разом** | **42** |

---
### Висновок
- **Що зроблено:** написав перевірку даних (`assert`, `ValueError`, власна перевірка числа), функції `count_vowels`, `divide`, `celsius_to_fahrenheit`, доповнив і виправив `Figure`, написав 42 тести на `unittest`.
- **Чи досягнуто мети:** так, `Ran 42 tests ... OK`.
- **Нові знання:** `assert` вимикається з `python -O`, тому для перевірки аргументів потрібен `raise`; `True` проходить числові перевірки, бо `bool` — це підклас `int`; `subTest` показує, на якому наборі даних упав тест; `patch` з `side_effect` імітує кілька введень поспіль.
- **Чи вдалось відповісти на всі питання:** так.
- **Чи вдалося виконати всі завдання:** так, усі пункти ⭐ і 🔥.
- **Складності:** один тест упав через мою помилку в очікуваному значенні, тож очікуване значення в тесті теж треба перевіряти.
- **Feedback:** формат зручний, тести одразу показують, що зламано.
- **Suggestions:** оновити пункт ⭐5 README, бо тест довжини в прикладі вже розкоментований.
