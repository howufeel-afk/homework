"""Синтаксический разбор исходного языка с помощью Lark."""

from lark import Lark, UnexpectedInput

GRAMMAR = r"""
    start: definition*
    definition: _DEF NAME "=" value ";"
    ?value: HEX -> number
          | REF -> reference
          | array
    array: "(" _LIST value* ")"

    _DEF: /def(?![a-zA-Z0-9_])/
    _LIST: /list(?![a-zA-Z0-9_])/
    NAME: /[a-z][a-z0-9_]*/
    HEX: /0[xX][0-9a-fA-F]+(?![a-zA-Z0-9_])/
    REF: /\$[a-z][a-z0-9_]*\$/
    LINE_COMMENT: /'[^\r\n]*/
    BLOCK_COMMENT: /#=[\s\S]*?=#/
    %import common.WS
    %ignore WS
    %ignore LINE_COMMENT
    %ignore BLOCK_COMMENT
"""

PARSER = Lark(GRAMMAR, parser="lalr", propagate_positions=True)


class ConfigError(ValueError):
    """Ошибка исходного конфигурационного языка."""


def parse(source):
    """Построить дерево разбора или сообщить позицию ошибки."""
    try:
        return PARSER.parse(source)
    except UnexpectedInput as error:
        context = error.get_context(source).rstrip()
        message = (
            f"Синтаксическая ошибка: строка {error.line}, "
            f"столбец {error.column}\n{context}"
        )
        raise ConfigError(message) from error
