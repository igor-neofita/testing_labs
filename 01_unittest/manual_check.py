"""Ручна перевірка: об'єкти Figure, assert, ValueError, власна перевірка числа."""
from figure import Figure
from validators import check_positive_with_assert, create_name, parse_positive_number


def show(title, func, *args):
    try:
        print(f"{title}: {func(*args)!r}")
    except Exception as error:  # для демонстрації показуємо будь-яку помилку
        print(f"{title}: {type(error).__name__}: {error}")


def main() -> None:
    print("=== Figure: ручна перевірка властивостей ===")
    for figure_type, length in [("квадрат", 5), ("прямокутник", 2.5), ("трикутник", 7)]:
        f = Figure(figure_type, length)
        print(f"{f.get_figure_type:<12} довжина={f.get_figure_length:<4} кутів={f.get_angles()}")
    show("Figure('коло', 1)", Figure, "коло", 1)
    show("Figure('квадрат', 0)", Figure, "квадрат", 0)
    show("Figure('квадрат', -3)", Figure, "квадрат", -3)

    print("\n=== assert та raise ValueError ===")
    show("check_positive_with_assert(10)", check_positive_with_assert, 10)
    show("check_positive_with_assert(-1)", check_positive_with_assert, -1)
    show("create_name('Ігор')", create_name, "Ігор")
    show("create_name('')", create_name, "")

    print("\n=== Власна перевірка введеного числа ===")
    for text in ["42", "3,14", " 0.5 ", "0", "-7", "abc", "", "inf"]:
        show(f"parse_positive_number({text!r})", parse_positive_number, text)


if __name__ == "__main__":
    main()
