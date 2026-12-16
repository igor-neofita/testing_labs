"""Точка входу: python cli.py <файл> — друкує опис фігур, збережених у файлі."""
import sys

from storage import load_figures, print_figures


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print("Використання: python cli.py <файл>", file=sys.stderr)
        return 2
    try:
        figures = load_figures(args[0])
    except (OSError, ValueError) as error:
        print(f"Помилка: {error}", file=sys.stderr)
        return 1
    print_figures(figures)
    return 0


if __name__ == "__main__":  # pragma: no cover  (лише виклик main(), яку тестують напряму)
    sys.exit(main())
