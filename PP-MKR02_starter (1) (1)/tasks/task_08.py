
"""МКР. Завдання 08: Безпечний розбір чисел."""


class ParseError(Exception):
    """Помилка розбору числа."""


def parse_one(text: str) -> float:
    """Перетворює рядок на число або викликає ParseError."""
    cleaned = text.strip()

    # Дозволено: 12, -12, 2.5, -2.5
    # Крапка має бути між цифрами.
    import re

    if not re.fullmatch(r"-?\d+(?:\.\d+)?", cleaned):
        raise ParseError(f"Некоректне число: {text}")

    return float(cleaned)


def parse_numbers(items: list) -> tuple:
    """Розбирає список чисел і збирає помилки."""
    numbers = []
    errors = []

    for i, item in enumerate(items, start=1):
        try:
            numbers.append(parse_one(item))
        except ParseError as error:
            errors.append(f"Елемент {i}: {error}")

    return numbers, errors
