import unittest

from temperature import ABSOLUTE_ZERO_C, celsius_to_fahrenheit


class TestCelsiusToFahrenheit(unittest.TestCase):
    """За мотивами матеріалів групи: assert проти методів unittest, subTest."""

    def test_with_plain_assert(self):
        assert celsius_to_fahrenheit(0.0) == 32.0, "Expected 32!"
        assert celsius_to_fahrenheit(100.0) == 212.0, "Expected 212!"

    def test_with_unittest_asserts(self):
        self.assertEqual(32.0, celsius_to_fahrenheit(0.0))
        self.assertEqual(212.0, celsius_to_fahrenheit(100.0))
        self.assertIsInstance(celsius_to_fahrenheit(36.6), float)
        self.assertAlmostEqual(97.88, celsius_to_fahrenheit(36.6))

    def test_subtests(self):
        # перехід через 0 і значення різного порядку
        cases = [(0, 32), (-40, -40), (100, 212), (36.6, 97.88), (-10, 14), (10_000, 18_032)]
        for celsius, fahrenheit in cases:
            with self.subTest(celsius=celsius):
                self.assertAlmostEqual(fahrenheit, celsius_to_fahrenheit(celsius))

    def test_absolute_zero_boundary(self):
        self.assertAlmostEqual(-459.67, celsius_to_fahrenheit(ABSOLUTE_ZERO_C))
        with self.assertRaises(ValueError):
            celsius_to_fahrenheit(-273.16)

    def test_wrong_type(self):
        for value in ("0", None, True):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    celsius_to_fahrenheit(value)


if __name__ == "__main__":
    unittest.main(verbosity=2)
