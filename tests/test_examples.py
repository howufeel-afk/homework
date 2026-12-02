"""Проверки трёх предметных областей из задания."""

import tomllib
import unittest
from pathlib import Path

from src.toml_writer import translate

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def read_example(name):
    """Преобразовать пример и прочитать результат TOML-парсером."""
    source = (EXAMPLES / name).read_text(encoding="utf-8")
    return tomllib.loads(translate(source))


class ExampleTests(unittest.TestCase):
    """Сравнение всех значений с ожидаемыми."""

    def test_network(self):
        """Сетевые параметры и подстановки портов."""
        self.assertEqual(read_example("network.cfg"), {
            "http_port": 80, "https_port": 443,
            "allowed_ports": [80, 443], "ip_address": [192, 168, 0, 1],
        })

    def test_graphics(self):
        """Размер экрана и вложенная палитра."""
        self.assertEqual(read_example("graphics.cfg"), {
            "width": 1920, "height": 1080, "resolution": [1920, 1080],
            "palette": [[255, 0, 0], [0, 255, 0], [0, 0, 255]],
        })

    def test_warehouse(self):
        """Лимиты и ссылки на массивы остатков."""
        self.assertEqual(read_example("warehouse.cfg"), {
            "limit": 100, "zone_a": [10, 20, 30],
            "zone_b": [5, 15, 25], "stock": [[10, 20, 30], [5, 15, 25]],
            "limits": [100, 100],
        })
