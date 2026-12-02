"""Интеграционные тесты запуска через CLI."""

import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def invoke(*args):
    """Запустить модуль так же, как пользователь в терминале."""
    return subprocess.run(
        [sys.executable, "-X", "utf8", "-m", "src.main", *map(str, args)],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
        check=False,
    )


class CliTests(unittest.TestCase):
    """Проверки аргументов, чтения, записи и сообщений об ошибках."""

    def setUp(self):
        """Создать временные входной и выходной пути."""
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.input_path = Path(directory.name) / "input.cfg"
        self.output_path = Path(directory.name) / "result.toml"

    def test_success(self):
        """Корректный файл переводится в TOML."""
        self.input_path.write_text("def a = 0x2a;", encoding="utf-8")
        result = invoke("-i", self.input_path, "-o", self.output_path)
        self.assertEqual(result.returncode, 0, result.stderr)
        with self.output_path.open("rb") as file:
            self.assertEqual(tomllib.load(file), {"a": 42})

    def test_bad_syntax(self):
        """При ошибке не создаётся выходной файл."""
        self.input_path.write_text("def a = 2;", encoding="utf-8")
        result = invoke("-i", self.input_path, "-o", self.output_path)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Синтаксическая ошибка", result.stderr)
        self.assertFalse(self.output_path.exists())

    def test_semantic_error(self):
        """При неизвестной константе старый результат не портится."""
        self.input_path.write_text("def a = $missing$;", encoding="utf-8")
        self.output_path.write_text("a = 1\n", encoding="utf-8")
        result = invoke("-i", self.input_path, "-o", self.output_path)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("неизвестная константа", result.stderr)
        self.assertEqual(self.output_path.read_text(), "a = 1\n")

    def test_missing_file(self):
        """Отсутствующий входной файл приводит к сообщению об ошибке."""
        result = invoke("-i", self.input_path, "-o", self.output_path)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Ошибка", result.stderr)

    def test_required_arguments(self):
        """CLI требует оба пути."""
        result = invoke("-i", self.input_path)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--output", result.stderr)

    def test_help(self):
        """Справка содержит параметры входа и выхода."""
        result = invoke("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--input", result.stdout)
        self.assertIn("--output", result.stdout)
