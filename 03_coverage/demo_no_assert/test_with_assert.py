"""ДЕМО: той самий виклик, але з перевіркою очікуваного значення."""
import pytest

from figure import Figure


@pytest.mark.parametrize(("figure_type", "expected"), [("квадрат", 4), ("прямокутник", 4), ("трикутник", 3)])
def test_get_angles_with_assert(figure_type, expected):
    assert Figure(figure_type, 1).get_angles() == expected
