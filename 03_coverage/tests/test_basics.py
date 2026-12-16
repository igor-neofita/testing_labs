"""Основи pytest: звичайні функції, assert, pytest.raises."""
import pytest

from figure import Figure


@pytest.mark.unit
def test_triangle_type():
    triangle = Figure("трикутник", 4)
    assert triangle.type == "трикутник"


@pytest.mark.unit
def test_square_angles():
    assert Figure("квадрат", 1).get_angles() == 4


def test_figure_length_property():
    assert Figure("прямокутник", 2.5).get_figure_length == 2.5


def test_describe():
    assert Figure("трикутник", 3).describe() == "трикутник: сторона 3 см, кутів 3"


def test_invalid_length_raises():
    with pytest.raises(ValueError):
        Figure("квадрат", 0)


def test_invalid_figure_message():
    # match перевіряє текст повідомлення (регулярний вираз)
    with pytest.raises(ValueError, match="Невідомий тип фігури: 'коло'"):
        Figure("коло", 1)


def test_exception_info():
    with pytest.raises(TypeError) as exc_info:
        Figure("квадрат", "5")
    assert "числом" in str(exc_info.value)
