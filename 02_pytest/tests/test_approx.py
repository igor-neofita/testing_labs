"""pytest.approx: порівняння дробових чисел з допуском (прийом з матеріалів групи 2025_kn31_oop).

У класі Figure немає площі чи периметра, тому дробові результати беремо з реального
validators.divide і з довжини Figure, обчисленої через divide.
"""
import pytest

import validators
from figure import Figure


def test_float_error_is_real():
    """Чому потрібен approx: точне == для дробів падає через похибку двійкового представлення."""
    result = validators.divide(0.3, 0.1)

    assert result != 3                      # 0.3 / 0.1 = 2.9999999999999996
    assert result == pytest.approx(3)       # з допуском (за замовчуванням rel=1e-6) — рівні


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        (1, 3, 0.3333333),         # нескінченний дріб: 7 знаків (6 замало для rel=1e-6)
        (2, 3, 0.6666667),
        (10, 4, 2.5),              # точний результат теж проходить через approx
        (-7, 2, -3.5),             # від'ємні числа
        (0.1 + 0.2, 1, 0.3),       # класичне 0.30000000000000004
        (1e-9, 3, 3.333333e-10),   # дуже малі числа: відносний допуск працює й тут
    ],
    ids=["1/3", "2/3", "exact", "negative", "0.1+0.2", "tiny"],
)
def test_divide_approx(a, b, expected):
    assert validators.divide(a, b) == pytest.approx(expected)


def test_approx_tolerance_matters():
    """Допуск — не «будь-що схоже»: занадто грубе очікування не проходить без явного rel."""
    third = validators.divide(1, 3)

    assert third != pytest.approx(0.333)               # різниця 0.1% > rel=1e-6
    assert third == pytest.approx(0.333, rel=1e-2)     # явний відносний допуск 1%
    assert validators.divide(1e-15, 10) == pytest.approx(0, abs=1e-12)  # біля нуля потрібен abs


def test_approx_for_list_and_figure_length():
    """approx працює і для списків; довжина Figure з дробу зберігається без втрат."""
    lengths = [validators.divide(1, n) for n in (3, 6, 7)]
    assert lengths == pytest.approx([0.333333, 0.166667, 0.142857], rel=1e-5)

    figure = Figure("трикутник", validators.divide(0.7, 0.1))   # 6.999999999999999
    assert figure.get_figure_length != 7
    assert figure.get_figure_length == pytest.approx(7)


def test_divide_by_zero_is_not_approximated():
    """Некоректне значення: ділення на нуль — виняток, а не «майже нескінченність»."""
    with pytest.raises(ZeroDivisionError):
        validators.divide(1, 0)
