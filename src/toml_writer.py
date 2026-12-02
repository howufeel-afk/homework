"""Вывод поддерживаемых языком типов в формате TOML."""

from .compiler import evaluate


def format_value(value):
    """Представить целое число или вложенный массив в TOML."""
    if isinstance(value, list):
        return "[" + ", ".join(map(format_value, value)) + "]"
    return str(value)


def to_toml(constants):
    """Сформировать пары ключ = значение в порядке объявления."""
    return "".join(
        f"{name} = {format_value(value)}\n"
        for name, value in constants.items()
    )


def translate(source):
    """Преобразовать исходный текст в TOML."""
    return to_toml(evaluate(source))
