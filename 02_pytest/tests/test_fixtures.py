"""Fixtures: залежності, scope, yield, autouse."""
import os

import pytest

from figure import Figure
from tests.conftest import CREATED

pytestmark = pytest.mark.fixtures


# --- fixture з довжиною 10 (length -> square з conftest.py) ---
def test_square_fixture_type(square):
    assert square.get_figure_type == "квадрат"


def test_square_fixture_length(square):
    assert square.get_figure_length == 10


def test_square_fixture_angles(square):
    assert square.get_angles() == 4


@pytest.fixture
def same_square_twice(square):
    return square


def test_fixture_reused_within_one_test(square, same_square_twice):
    """У межах одного тесту pytest повертає той самий об'єкт fixture, а не новий."""
    assert square is same_square_twice


def test_function_scope_gives_new_object(square):
    """scope="function": зміна об'єкта в цьому тесті не вплине на інші тести."""
    square.length = 99
    assert square.get_figure_length == 99


def test_function_scope_not_affected(square):
    assert square.get_figure_length == 10


# --- перевизначення fixture на рівні модуля ---
@pytest.mark.parametrize("length", [3])
def test_override_length_via_parametrize(square):
    """Параметр з назвою fixture (length) замінює її значення для залежної fixture square."""
    assert square.get_figure_length == 3


# --- scope="module": одна fixture у двох тестах ---
def test_module_fixture_first(allowed_figures):
    assert "квадрат" in allowed_figures
    assert CREATED["allowed_figures"] == 1


def test_module_fixture_second(allowed_figures):
    assert len(allowed_figures) == 3
    assert CREATED["allowed_figures"] == 1  # не створювалась удруге


# --- yield: підготовка та очищення ---
@pytest.fixture
def text_file(tmp_path):
    path = tmp_path / "result.txt"
    path.write_text("готово", encoding="utf-8")
    yield path                      # тут виконується тест
    path.unlink()                   # очищення після тесту
    assert not path.exists()        # якщо очищення не спрацює, pytest покаже ERROR at teardown


def test_text_file(text_file):
    assert text_file.read_text(encoding="utf-8") == "готово"


def test_text_file_is_separate_per_test(text_file, tmp_path):
    """tmp_path і text_file створюються заново для кожного тесту."""
    assert text_file.parent == tmp_path
    assert [p.name for p in tmp_path.iterdir()] == ["result.txt"]


# --- autouse fixture з conftest.py ---
def test_autouse_sets_units():
    """Цей тест не просить fixed_units, але autouse-fixture вже встановила змінну."""
    assert os.environ["FIGURE_UNITS"] == "см"
    assert Figure("квадрат", 2).describe().endswith("2 см, кутів 4")
