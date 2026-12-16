"""Спільні fixtures: pytest знаходить їх автоматично для всіх тестів у tests/."""
import pytest

from figure import Figure

# Лічильник, щоб показати, скільки разів pytest створив fixture з scope="module"
CREATED = {"allowed_figures": 0}


@pytest.fixture(autouse=True)
def fixed_units(monkeypatch):
    """autouse: перед КОЖНИМ тестом фіксуємо змінну оточення FIGURE_UNITS.

    Так результат describe() не залежить від того, що встановлено в системі.
    monkeypatch сам поверне попереднє значення після тесту.
    """
    monkeypatch.setenv("FIGURE_UNITS", "см")


@pytest.fixture
def length():
    return 10


@pytest.fixture
def square(length):
    """Fixture залежить від іншої fixture (length)."""
    return Figure("квадрат", length)


@pytest.fixture(scope="module")
def allowed_figures():
    """Створюється один раз на модуль і повторно використовується тестами."""
    CREATED["allowed_figures"] += 1
    return tuple(Figure.FIGURES)  # tuple — незмінний, тести не зможуть зіпсувати спільні дані


def pytest_make_parametrize_id(config, val, argname):
    """Хук: читабельні ID для рядкових параметрів (pytest за замовчуванням екранує кирилицю як \\uXXXX)."""
    if isinstance(val, str):
        return repr(val)
    return None  # для інших типів — стандартна поведінка pytest
