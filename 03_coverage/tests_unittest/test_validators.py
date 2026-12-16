import io
import unittest
from unittest.mock import patch

from validators import (
    ask_until_valid,
    check_positive_with_assert,
    create_name,
    divide,
    parse_positive_number,
    read_positive_number,
)


class TestAssertAndValueError(unittest.TestCase):
    def test_assert_positive(self):
        self.assertEqual(5, check_positive_with_assert(5))

    def test_assert_fails_for_negative(self):
        with self.assertRaises(AssertionError):
            check_positive_with_assert(-1)

    def test_create_name(self):
        self.assertEqual("Ігор", create_name("  Ігор "))

    def test_create_empty_name(self):
        for name in ("", "   "):
            with self.subTest(name=repr(name)):
                with self.assertRaises(ValueError):
                    create_name(name)


class TestDivide(unittest.TestCase):
    def test_divide(self):
        self.assertEqual(2, divide(10, 5))
        self.assertAlmostEqual(0.333333, divide(1, 3), places=6)
        self.assertEqual(-2.5, divide(5, -2))

    def test_divide_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            divide(1, 0)


class TestParsePositiveNumber(unittest.TestCase):
    def test_valid_input(self):
        cases = {"5": 5.0, " 7 ": 7.0, "2.5": 2.5, "2,5": 2.5, "1e3": 1000.0}
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(expected, parse_positive_number(text))

    def test_boundary_values(self):
        self.assertEqual(0.0001, parse_positive_number("0.0001"))
        for text in ("0", "-0", "0.0"):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    parse_positive_number(text)

    def test_invalid_input(self):
        for text in ("", "   ", "abc", "5a", "-3", "nan", "inf", "1,2,3"):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    parse_positive_number(text)

    def test_not_a_string(self):
        with self.assertRaises(TypeError):
            parse_positive_number(5)


class TestInputWithMock(unittest.TestCase):
    @patch("builtins.input", return_value="5")
    def test_read_positive_number_default_prompt(self, mock_input):
        # patch підміняє лише введення; перевіряється реальна функція read_positive_number
        self.assertEqual(5.0, read_positive_number())
        mock_input.assert_called_once_with("Введіть додатне число: ")

    @patch("builtins.input", return_value="12,5")
    def test_read_positive_number(self, mock_input):
        self.assertEqual(12.5, read_positive_number("Число: "))
        mock_input.assert_called_once_with("Число: ")

    @patch("builtins.input", return_value="-4")
    def test_read_negative_number(self, mock_input):
        with self.assertRaises(ValueError):
            read_positive_number()

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("builtins.input", side_effect=["abc", "0", "3"])
    def test_ask_until_valid_retries(self, mock_input, mock_stdout):
        self.assertEqual(3.0, ask_until_valid(attempts=3))
        self.assertEqual(3, mock_input.call_count)
        self.assertIn("не є числом", mock_stdout.getvalue())

    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("builtins.input", side_effect=["", "x"])
    def test_ask_until_valid_gives_up(self, mock_input, mock_stdout):
        with self.assertRaises(ValueError):
            ask_until_valid(attempts=2)
        self.assertEqual(2, mock_input.call_count)


if __name__ == "__main__":
    unittest.main(verbosity=2)
