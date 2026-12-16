import os


class Figure:
    """Фігура (основа — 01_unittest/figure.py, який виріс з прикладу it_college).

    - неправильні аргументи піднімають ValueError/TypeError (а не assert);
    - get_angles повертає кількість кутів;
    - describe додано в цій роботі: одиниці беруться зі змінної оточення FIGURE_UNITS.
    """

    ANGLES = {"квадрат": 4, "прямокутник": 4, "трикутник": 3}
    FIGURES = list(ANGLES)

    def __init__(self, figure_type: str, length: float) -> None:
        if figure_type not in self.ANGLES:
            raise ValueError(f"Невідомий тип фігури: {figure_type!r}")
        if isinstance(length, bool) or not isinstance(length, (int, float)):
            raise TypeError("Довжина має бути числом")
        if length <= 0:
            raise ValueError("Довжина має бути більшою за 0!")
        self.type = figure_type
        self.length = length

    @property
    def get_figure_type(self) -> str:
        return self.type

    @property
    def get_figure_length(self) -> float:
        return self.length

    def get_angles(self) -> int:
        """Кількість кутів фігури."""
        return self.ANGLES[self.type]

    def describe(self) -> str:
        units = os.environ.get("FIGURE_UNITS", "см")
        return f"{self.type}: сторона {self.length} {units}, кутів {self.get_angles()}"
