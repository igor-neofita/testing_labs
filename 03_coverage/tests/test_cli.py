"""Тести функції main() з cli.py — уся логіка точки входу перевіряється тут."""
import pytest

import cli

pytestmark = pytest.mark.io


@pytest.fixture
def figures_file(tmp_path):
    path = tmp_path / "figures.txt"
    path.write_text("квадрат;5\nтрикутник;2.5\n", encoding="utf-8")
    return path


def test_main_prints_figures(figures_file, capsys):
    assert cli.main([str(figures_file)]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "квадрат: сторона 5.0 см, кутів 4",
        "трикутник: сторона 2.5 см, кутів 3",
    ]


@pytest.mark.parametrize("argv", [[], ["a.txt", "b.txt"]], ids=["no-args", "two-args"])
def test_main_wrong_arguments(argv, capsys):
    assert cli.main(argv) == 2
    assert "Використання" in capsys.readouterr().err


def test_main_missing_file(tmp_path, capsys):
    assert cli.main([str(tmp_path / "nope.txt")]) == 1
    assert "Помилка" in capsys.readouterr().err


def test_main_invalid_file(tmp_path, capsys):
    path = tmp_path / "bad.txt"
    path.write_text("коло;1\n", encoding="utf-8")
    assert cli.main([str(path)]) == 1
    assert "Невідомий тип" in capsys.readouterr().err


def test_main_reads_sys_argv(figures_file, monkeypatch, capsys):
    """argv=None: аргументи беруться з sys.argv, як при запуску python cli.py <файл>."""
    monkeypatch.setattr("sys.argv", ["cli.py", str(figures_file)])
    assert cli.main() == 0
    assert "квадрат" in capsys.readouterr().out
