"""Юніт-тести: одна чиста функція validate_title, без БД, файлів і HTTP."""
import pytest

from app import validate_title

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        ({"title": "Вивчити pytest"}, "Вивчити pytest"),
        ({"title": "  з пробілами  "}, "з пробілами"),
        ({"title": "x", "extra": 1}, "x"),
    ],
    ids=["simple", "strip", "extra-field"],
)
def test_validate_title_ok(data, expected):
    assert validate_title(data) == expected


@pytest.mark.parametrize(
    ("data", "message"),
    [
        ({}, "обов'язковим"),
        ({"title": ""}, "обов'язковим"),
        ({"title": "   "}, "обов'язковим"),
        ({"title": 123}, "рядком"),
        ({"title": None}, "рядком"),
        (None, "JSON-об'єктом"),
        (["title"], "JSON-об'єктом"),
        ("title", "JSON-об'єктом"),
    ],
    ids=["no-title", "empty", "spaces", "int", "null", "no-json", "list", "string"],
)
def test_validate_title_errors(data, message):
    with pytest.raises(ValueError, match=message):
        validate_title(data)
