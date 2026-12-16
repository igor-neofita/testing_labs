"""Вбудовані fixtures pytest: tmp_path, capsys, monkeypatch."""
import pytest

import validators
from figure import Figure
from storage import load_figures, print_figures, save_figures

pytestmark = pytest.mark.io


@pytest.fixture
def figures():
    return [Figure("квадрат", 5), Figure("трикутник", 2.5), Figure("прямокутник", 1)]


# --- tmp_path ---
def test_save_and_load(tmp_path, figures):
    path = tmp_path / "figures.txt"
    assert save_figures(figures, path) == 3
    loaded = load_figures(path)
    assert [(f.type, f.length) for f in loaded] == [("квадрат", 5), ("трикутник", 2.5), ("прямокутник", 1)]


def test_save_empty_list(tmp_path):
    path = tmp_path / "empty.txt"
    assert save_figures([], path) == 0
    assert load_figures(path) == []


def test_load_skips_blank_lines(tmp_path):
    path = tmp_path / "blank.txt"
    path.write_text("квадрат;2\n\n   \nтрикутник;3\n", encoding="utf-8")
    assert len(load_figures(path)) == 2


@pytest.mark.parametrize(
    ("content", "error"),
    [
        ("квадрат-2\n", "неправильний формат"),
        ("квадрат;два\n", "неправильний формат"),
        ("коло;2\n", "Невідомий тип"),
        ("квадрат;-2\n", "більшою за 0"),
    ],
    ids=["no-separator", "length-not-number", "unknown-type", "negative-length"],
)
def test_load_invalid_file(tmp_path, content, error):
    path = tmp_path / "bad.txt"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError, match=error):
        load_figures(path)


def test_load_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_figures(tmp_path / "nope.txt")


# --- capsys ---
def test_print_figures(capsys, figures):
    print_figures(figures)
    captured = capsys.readouterr()
    assert captured.out.splitlines() == [
        "квадрат: сторона 5 см, кутів 4",
        "трикутник: сторона 2.5 см, кутів 3",
        "прямокутник: сторона 1 см, кутів 4",
    ]
    assert captured.err == ""


# --- monkeypatch ---
def test_units_from_environment(monkeypatch):
    monkeypatch.setenv("FIGURE_UNITS", "мм")
    assert Figure("квадрат", 7).describe() == "квадрат: сторона 7 мм, кутів 4"


def test_default_units_when_variable_missing(monkeypatch):
    monkeypatch.delenv("FIGURE_UNITS", raising=False)
    assert "см" in Figure("квадрат", 7).describe()


def test_input_with_monkeypatch(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda prompt="": "12,5")
    assert validators.read_positive_number() == 12.5


def test_ask_until_valid_with_monkeypatch(monkeypatch, capsys):
    answers = iter(["abc", "0", "3"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))
    assert validators.ask_until_valid(attempts=3) == 3.0
    out = capsys.readouterr().out
    assert "'abc' не є числом" in out
    assert "більшим за нуль" in out


def test_monkeypatch_setattr_function(monkeypatch):
    """Як у матеріалах групи: тимчасово підміняємо функцію модуля."""
    monkeypatch.setattr(validators, "parse_positive_number", lambda text: -1.0)
    monkeypatch.setattr("builtins.input", lambda prompt="": "будь-що")
    assert validators.read_positive_number() == -1.0
