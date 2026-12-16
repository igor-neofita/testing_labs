"""Функції для роботи з текстом."""

VOWELS = set("aeiou" + "аеєиіїоуюя")


def count_symbols(text: str) -> int:
    return len(text)


def count_vowels(text: str) -> int:
    """Рахує голосні латинські (a, e, i, o, u) та українські літери без урахування регістру."""
    if not isinstance(text, str):
        raise TypeError("Очікується рядок")
    return sum(1 for char in text.lower() if char in VOWELS)
