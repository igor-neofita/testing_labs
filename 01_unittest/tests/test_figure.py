import unittest

from figure import Figure


class TestFigure(unittest.TestCase):
    """Тести класу Figure із повним життєвим циклом."""

    @classmethod
    def setUpClass(cls) -> None:
        # Виконується один раз перед усіма тестами класу
        cls.expected_angles = {"квадрат": 4, "прямокутник": 4, "трикутник": 3}
        cls.valid_lengths = (1, 5, 10, 10_000, 0.5)
        cls.invalid_lengths = (0, -1, -0.1, -100)

    @classmethod
    def tearDownClass(cls) -> None:
        # Виконується один раз після всіх тестів класу
        del cls.expected_angles, cls.valid_lengths, cls.invalid_lengths

    def setUp(self) -> None:
        # Демонстрація життєвого циклу тестів (вимога README, розділ «Життєвий цикл тесту»):
        # setUp виконується перед кожним тестом, тому кожен тест отримує новий об'єкт
        # і не залежить від змін, зроблених іншими тестами.
        self.square = Figure("квадрат", 5)

    def tearDown(self) -> None:
        del self.square

    # --- правильні значення ---
    def test_figure_type(self):
        self.assertEqual("квадрат", self.square.get_figure_type)

    def test_figure_length(self):
        self.assertEqual(5, self.square.get_figure_length)

    def test_figure_lengths_subtest(self):
        for length in self.valid_lengths:
            with self.subTest(length=length):
                self.assertEqual(length, Figure("квадрат", length).get_figure_length)

    def test_all_figure_types_subtest(self):
        for figure_type in Figure.FIGURES:
            with self.subTest(figure_type=figure_type):
                figure = Figure(figure_type, 3)
                self.assertEqual(figure_type, figure.get_figure_type)
                self.assertEqual(3, figure.get_figure_length)

    def test_get_angles(self):
        cases = [("квадрат", 4), ("прямокутник", 4), ("трикутник", 3)]
        for figure_type, angles in cases:
            with self.subTest(figure_type=figure_type):
                self.assertEqual(angles, Figure(figure_type, 2).get_angles())

    def test_known_types_match_angles_table(self):
        # кожен тип із Figure.FIGURES є в таблиці очікувань, і get_angles() повертає очікуване значення
        self.assertCountEqual(self.expected_angles.keys(), Figure.FIGURES)
        for figure_type in Figure.FIGURES:
            with self.subTest(figure_type=figure_type):
                self.assertEqual(self.expected_angles[figure_type], Figure(figure_type, 1).get_angles())

    # --- граничні значення ---
    def test_minimal_positive_length(self):
        self.assertEqual(0.001, Figure("трикутник", 0.001).get_figure_length)

    def test_zero_length(self):
        with self.assertRaises(ValueError):
            Figure("квадрат", 0)

    # --- неправильні значення ---
    def test_negative_length(self):
        for length in self.invalid_lengths:
            with self.subTest(length=length):
                with self.assertRaises(ValueError):
                    Figure("прямокутник", length)

    def test_unknown_figure_type(self):
        for figure_type in ("коло", "", "Квадрат", "square"):
            with self.subTest(figure_type=figure_type):
                with self.assertRaises(ValueError):
                    Figure(figure_type, 1)

    def test_length_wrong_type(self):
        for length in ("5", None, True, [5]):
            with self.subTest(length=length):
                with self.assertRaises(TypeError):
                    Figure("квадрат", length)


if __name__ == "__main__":
    unittest.main(verbosity=2)
