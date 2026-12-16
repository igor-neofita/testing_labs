class Figure:
    """Фігура (на основі example/testing/01_general_and_unittest/app.py).

    Зміни порівняно з прикладом:
    - assert замінено на raise ValueError/TypeError: assert вимикається
      при запуску `python -O`, і тоді неправильні дані проходили б перевірку;
    - True/False не вважаються довжиною (bool є підкласом int);
    - додано метод get_angles.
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
