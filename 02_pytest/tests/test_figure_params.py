"""Параметризація: правильні, неправильні та граничні значення."""
import random

import pytest

from figure import Figure

pytestmark = pytest.mark.figure  # маркер для всіх тестів цього модуля


@pytest.mark.parametrize("figure_type", Figure.FIGURES)
def test_allowed_figure(figure_type):
    assert Figure(figure_type, 1).type == figure_type


@pytest.mark.parametrize(
    ("figure_type", "angles"),
    [("квадрат", 4), ("прямокутник", 4), ("трикутник", 3)],
)
def test_angles(figure_type, angles):
    assert Figure(figure_type, 1).get_angles() == angles


@pytest.mark.parametrize("figure_type", ["коло", "", "Квадрат", "square", " квадрат", "ромб"])
def test_invalid_figure_type(figure_type):
    with pytest.raises(ValueError):
        Figure(figure_type, 1)


@pytest.mark.parametrize("length", [0, 0.0, -0.001, -1, -100])
def test_invalid_length_value(length):
    with pytest.raises(ValueError):
        Figure("квадрат", length)


@pytest.mark.parametrize(
    "length",
    ["5", None, True, False, [5]],
    ids=["str", "None", "True", "False", "list"],
)
def test_invalid_length_type(length):
    with pytest.raises(TypeError):
        Figure("квадрат", length)


@pytest.mark.parametrize("length", [0.001, 1, 10, 1e9])
def test_boundary_valid_length(length):
    assert Figure("трикутник", length).get_figure_length == length


@pytest.mark.parametrize("figure_type", Figure.FIGURES)
@pytest.mark.parametrize("length", [1, 7.5])
def test_all_combinations(figure_type, length):
    """Два декоратори parametrize дають усі комбінації: 3 типи x 2 довжини = 6 тестів."""
    figure = Figure(figure_type, length)
    assert (figure.type, figure.length) == (figure_type, length)


def test_random_lengths_with_seed():
    """Випадкові дані тільки з фіксованим seed: результат однаковий при кожному запуску."""
    rng = random.Random(42)
    lengths = [rng.uniform(0.001, 1000) for _ in range(100)]
    for length in lengths:
        assert Figure("квадрат", length).get_figure_length == length

    rng_again = random.Random(42)
    assert lengths == [rng_again.uniform(0.001, 1000) for _ in range(100)]


@pytest.mark.slow
def test_many_figures():
    figures = [Figure(Figure.FIGURES[i % 3], i + 1) for i in range(200_000)]
    assert sum(f.get_angles() for f in figures) == 200_000 // 3 * 11 + 4 + 4
