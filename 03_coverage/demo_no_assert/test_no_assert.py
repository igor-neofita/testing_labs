"""ДЕМО: тест виконує код, але НІЧОГО не перевіряє (README: «Чого coverage не доводить»)."""
from figure import Figure


def test_get_angles_no_assert():
    for figure_type in Figure.FIGURES:
        Figure(figure_type, 1).get_angles()   # результат ігнорується
