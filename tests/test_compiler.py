"""Проверки вычисления констант и формирования TOML."""

import tomllib
import unittest

from src.compiler import evaluate
from src.parser import ConfigError
from src.toml_writer import translate


class CompilerTests(unittest.TestCase):
    """Проверки семантики и соответствия TOML."""

    def test_numbers(self):
        """Числа преобразуются без потери значений."""
        self.assertEqual(evaluate("def a = 0XaF;"), {"a": 175})

    def test_references(self):
        """Ссылки на числа и массивы подставляются при трансляции."""
        source = "def a = 0x10; def b = (list $a$ 0x2); def c = $b$;"
        expected = {"a": 16, "b": [16, 2], "c": [16, 2]}
        self.assertEqual(evaluate(source), expected)

    def test_nested_references(self):
        """Массивы могут содержать вложенные массивы и ссылки."""
        source = "def a = (list 0x1); def b = (list $a$ (list $a$));"
        expected = {"a": [1], "b": [[1], [[1]]]}
        self.assertEqual(tomllib.loads(translate(source)), expected)

    def test_toml_format(self):
        """Проверка точного текста и независимого TOML-парсера."""
        source = "def a = 0Xff; def b = (list $a$ (list 0x0));"
        result = translate(source)
        self.assertEqual(result, "a = 255\nb = [255, [0]]\n")
        self.assertEqual(tomllib.loads(result), {"a": 255, "b": [255, [0]]})

    def test_empty_array(self):
        """Пустой массив преобразуется в TOML."""
        self.assertEqual(translate("def a = (list);"), "a = []\n")

    def test_empty_document(self):
        """Документ без объявлений даёт пустой TOML."""
        self.assertEqual(translate("#= comment =#"), "")

    def test_comments(self):
        """Оба вида комментариев игнорируются при вычислении."""
        source = "' ignore\ndef a = (list #= text =# 0x1 0X2);"
        self.assertEqual(translate(source), "a = [1, 2]\n")

    def test_undefined_reference(self):
        """Неизвестная ссылка, ссылка вперёд и самоссылка ошибочны."""
        for source in ["def a = $b$;", "def a = $a$;",
                       "def a = $b$; def b = 0x1;"]:
            with self.subTest(source=source):
                with self.assertRaisesRegex(ConfigError, "неизвестная"):
                    evaluate(source)

    def test_duplicate_definition(self):
        """Повторное объявление константы отклоняется."""
        with self.assertRaisesRegex(ConfigError, "повторное"):
            evaluate("def a = 0x1; def a = 0x2;")

    def test_independent_translations(self):
        """Константы не переносятся между вызовами транслятора."""
        evaluate("def a = 0x1;")
        with self.assertRaises(ConfigError):
            evaluate("def b = $a$;")
