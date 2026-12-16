"""Тести, дописані за звітом coverage: непокриті рядки й гілки validators.py.

Покриття ДО: validators.py 65.22%, Missing: 7-8, 13-15, 20, 30, 33, 39, 57.
"""
import math

import pytest

import validators

pytestmark = pytest.mark.unit


# --- рядки 7-8: check_positive_with_assert ---
def test_assert_positive_returns_number():
    assert validators.check_positive_with_assert(5) == 5


@pytest.mark.parametrize("number", [0, -1])
def test_assert_fails_for_not_positive(number):
    with pytest.raises(AssertionError, match="більшим за нуль"):
        validators.check_positive_with_assert(number)


# --- рядки 13-15: create_name, обидві частини умови `not name or not name.strip()` ---
def test_create_name_strips_spaces():
    assert validators.create_name("  Ігор ") == "Ігор"


@pytest.mark.parametrize("name", ["", "   "], ids=["empty", "only-spaces"])
def test_create_name_empty(name):
    with pytest.raises(ValueError, match="не може бути порожнім"):
        validators.create_name(name)


# --- рядок 20: divide ---
@pytest.mark.parametrize(("a", "b", "expected"), [(10, 5, 2), (5, -2, -2.5), (0, 3, 0)])
def test_divide(a, b, expected):
    assert validators.divide(a, b) == expected


def test_divide_by_zero():
    with pytest.raises(ZeroDivisionError):
        validators.divide(1, 0)


# --- гілки parse_positive_number ---
@pytest.mark.parametrize("value", [5, None, 2.5, b"5"])
def test_parse_not_a_string(value):  # рядок 30: if not isinstance(text, str) -> True
    with pytest.raises(TypeError, match="рядок"):
        validators.parse_positive_number(value)


@pytest.mark.parametrize("text", ["", "   ", "\t\n"])
def test_parse_empty(text):  # рядок 33: if not cleaned -> True
    with pytest.raises(ValueError, match="Порожнє введення"):
        validators.parse_positive_number(text)


@pytest.mark.parametrize("text", ["inf", "-inf", "nan", "1e400"])
def test_parse_not_finite(text):  # рядок 39: if not math.isfinite(number) -> True
    with pytest.raises(ValueError, match="скінченним"):
        validators.parse_positive_number(text)


@pytest.mark.parametrize(("text", "expected"), [("0.0001", 0.0001), ("1e3", 1000.0), (" 2,5 ", 2.5)])
def test_parse_valid_boundaries(text, expected):
    result = validators.parse_positive_number(text)
    assert result == expected and math.isfinite(result)


@pytest.mark.parametrize("text", ["0", "-0", "-3"])
def test_parse_not_positive(text):
    with pytest.raises(ValueError, match="більшим за нуль"):
        validators.parse_positive_number(text)


# --- рядок 57: цикл ask_until_valid закінчився без коректного числа ---
def test_ask_until_valid_gives_up(monkeypatch, capsys):
    answers = iter(["", "x"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))
    with pytest.raises(ValueError, match="за 2 спроби"):
        validators.ask_until_valid(attempts=2)
    assert capsys.readouterr().out.count("Помилка:") == 2


def test_ask_until_valid_zero_attempts(monkeypatch):
    """Граничний випадок: 0 спроб — цикл не виконується жодного разу, input() не викликається."""
    def fail_input(prompt=""):
        raise AssertionError("input() не мав викликатися")

    monkeypatch.setattr("builtins.input", fail_input)
    with pytest.raises(ValueError):
        validators.ask_until_valid(attempts=0)
