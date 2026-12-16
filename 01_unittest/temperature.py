"""Переведення температур (за матеріалами лабораторної групи)."""

ABSOLUTE_ZERO_C = -273.15


def celsius_to_fahrenheit(celsius: float) -> float:
    if isinstance(celsius, bool) or not isinstance(celsius, (int, float)):
        raise TypeError("Температура має бути числом")
    if celsius < ABSOLUTE_ZERO_C:
        raise ValueError("Температура нижча за абсолютний нуль")
    return celsius * 9 / 5 + 32
