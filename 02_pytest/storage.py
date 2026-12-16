"""Збереження та читання фігур у текстовий файл (для тестів з tmp_path)."""
from pathlib import Path

from figure import Figure


def save_figures(figures: list[Figure], path: Path) -> int:
    """Записує фігури рядками 'тип;довжина'. Повертає кількість записаних рядків."""
    lines = [f"{f.type};{f.length}" for f in figures]
    Path(path).write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    return len(lines)


def load_figures(path: Path) -> list[Figure]:
    """Читає фігури з файлу; порожні рядки пропускає, неправильні дані дають ValueError."""
    figures = []
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            figure_type, raw_length = line.split(";")
            length = float(raw_length)
        except ValueError:
            raise ValueError(f"Рядок {number}: неправильний формат {line!r}") from None
        figures.append(Figure(figure_type, length))
    return figures


def print_figures(figures: list[Figure]) -> None:
    for figure in figures:
        print(figure.describe())
