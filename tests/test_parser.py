"""Проверки грамматики варианта 25."""

import unittest

from src.parser import ConfigError, parse


class ParserTests(unittest.TestCase):
    """Проверки допустимых и ошибочных конструкций."""

    def test_hex_numbers(self):
        """Обе формы префикса, буквы разных регистров, ноль."""
        tree = parse("def a = 0x0; def b2_c = 0XAf; def d = 0xff;")
        self.assertEqual(len(tree.children), 3)

    def test_line_comment(self):
        """Однострочные комментарии не становятся командами."""
        tree = parse("' def bad = 77;\ndef a = 0x1; ' end")
        self.assertEqual(len(tree.children), 1)

    def test_block_comment(self):
        """Многострочный комментарий может содержать любой текст."""
        tree = parse("#=\n' def bad;\n=# def a = 0x1;")
        self.assertEqual(len(tree.children), 1)

    def test_nested_array(self):
        """Вложенные массивы и ссылки допустимы."""
        tree = parse("def a = 0x1; def b = (list $a$ (list 0x2));")
        self.assertEqual(len(tree.children), 2)

    def test_empty_array(self):
        """Пустой массив допустим."""
        tree = parse("def a = (list);")
        self.assertEqual(len(tree.children), 1)

    def test_invalid_syntax(self):
        """Ошибочные конструкции отклоняются с указанием позиции."""
        invalid = [
            "def a = 12;", "def a = 0x;", "def a = 0xG;",
            "def A = 0x1;", "def _a = 0x1;", "def 2a = 0x1;",
            "def a = 0x1", "def a = (list 0x1;",
            "def a = (list 0x1, 0x2);", "def a = $b;",
            "#= unfinished", "def a = \"text\";",
            "defa = 0x1;", "def a = (list0x1);", "def a = -0x1;",
            "def a = $ b $;", "def a = 0x1x2;",
        ]
        for source in invalid:
            with self.subTest(source=source):
                with self.assertRaisesRegex(ConfigError, "строка"):
                    parse(source)
