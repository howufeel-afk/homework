"""Вычисление констант и преобразование дерева разбора в данные."""

from lark import Transformer, v_args
from lark.exceptions import VisitError

from .parser import ConfigError, parse

HEX_BASE = 16


@v_args(inline=True)
class Evaluator(Transformer):
    """Вычислять значения в порядке объявления констант."""

    def __init__(self):
        """Создать независимую таблицу констант."""
        super().__init__()
        self.constants = {}

    def number(self, token):
        """Преобразовать шестнадцатеричный литерал в целое число."""
        return int(token, HEX_BASE)

    def reference(self, token):
        """Получить значение ранее объявленной константы."""
        name = str(token)[1:-1]
        if name not in self.constants:
            raise ConfigError(
                f"Строка {token.line}: неизвестная константа {name!r}"
            )
        return self.constants[name]

    def array(self, *values):
        """Собрать массив из вычисленных элементов."""
        return list(values)

    def definition(self, token, value):
        """Сохранить константу, запретив повторное объявление."""
        name = str(token)
        if name in self.constants:
            raise ConfigError(
                f"Строка {token.line}: повторное объявление {name!r}"
            )
        self.constants[name] = value

    def start(self, *_definitions):
        """Вернуть таблицу всех объявленных констант."""
        return self.constants


def evaluate(source):
    """Разобрать текст и вычислить все константы."""
    try:
        return Evaluator().transform(parse(source))
    except VisitError as error:
        if isinstance(error.orig_exc, ConfigError):
            raise error.orig_exc from error
        raise
