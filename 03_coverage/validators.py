"""Перевірка даних: assert, raise ValueError, власна перевірка введеного числа."""
import math


def check_positive_with_assert(number: float) -> float:
    """Перевірка через assert: зупиняє програму, якщо умова хибна."""
    assert number > 0, "Число має бути більшим за нуль!"
    return number


def create_name(name: str) -> str:
    """Перевірка аргументу через raise ValueError."""
    if not name or not name.strip():
        raise ValueError("Ім'я не може бути порожнім")
    return name.strip()


def divide(a: float, b: float) -> float:
    """Ділення; для b == 0 Python сам піднімає ZeroDivisionError."""
    return a / b


def parse_positive_number(text: str) -> float:
    """Власна перевірка введеного числа.

    Приймає рядок (як від input()), дозволяє кому як десятковий роздільник.
    Повертає додатне скінченне число або піднімає ValueError із поясненням.
    """
    if not isinstance(text, str):
        raise TypeError("Очікується рядок")
    cleaned = text.strip().replace(",", ".")
    if not cleaned:
        raise ValueError("Порожнє введення")
    try:
        number = float(cleaned)
    except ValueError:
        raise ValueError(f"'{text}' не є числом") from None
    if not math.isfinite(number):
        raise ValueError("Число має бути скінченним")
    if number <= 0:
        raise ValueError("Число має бути більшим за нуль")
    return number


def read_positive_number(prompt: str = "Введіть додатне число: ") -> float:
    """Функція з input(): читає одне значення та перевіряє його."""
    return parse_positive_number(input(prompt))


def ask_until_valid(prompt: str = "Введіть додатне число: ", attempts: int = 3) -> float:
    """Повторює запит, доки користувач не введе коректне число."""
    for _ in range(attempts):
        try:
            return read_positive_number(prompt)
        except ValueError as error:
            print(f"Помилка: {error}")
    raise ValueError(f"Коректне число не введено за {attempts} спроби")
