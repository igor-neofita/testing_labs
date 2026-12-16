import unittest

from text_utils import count_symbols, count_vowels


class TestCountSymbols(unittest.TestCase):
    def test_count_symbols(self):
        self.assertEqual(3, count_symbols("abc"))
        self.assertEqual(0, count_symbols(""))

    def test_count_symbols_spaces_and_unicode(self):
        self.assertEqual(1, count_symbols(" "))
        self.assertEqual(6, count_symbols("привіт"))


class TestCountVowels(unittest.TestCase):
    def test_latin_word(self):
        self.assertEqual(2, count_vowels("hello"))

    def test_upper_case(self):
        self.assertEqual(5, count_vowels("AEIOU"))

    def test_no_vowels(self):
        self.assertEqual(0, count_vowels("rhythm"))

    def test_empty_string(self):
        self.assertEqual(0, count_vowels(""))

    def test_digits_only(self):
        self.assertEqual(0, count_vowels("1234567890"))

    def test_digits_and_letters(self):
        self.assertEqual(2, count_vowels("a1b2e3"))

    def test_ukrainian_letters(self):
        cases = {
            "привіт": 2,
            "Їжак": 2,
            "ЄВРОПА": 3,
            "юнь": 1,
            "аеєиіїоуюя": 10,
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(expected, count_vowels(text))

    def test_mixed_languages(self):
        self.assertEqual(5, count_vowels("Hi, Україно"))  # i, у, а, ї, о

    def test_not_a_string(self):
        for value in (None, 123, ["a"]):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    count_vowels(value)


if __name__ == "__main__":
    unittest.main(verbosity=2)
