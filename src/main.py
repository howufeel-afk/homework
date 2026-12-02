"""Командная строка транслятора конфигураций."""

import argparse
import sys
from pathlib import Path

from .parser import ConfigError
from .toml_writer import translate


def build_parser():
    """Описать обязательные пути к входному и выходному файлам."""
    parser = argparse.ArgumentParser(description="Конфигурации в TOML")
    parser.add_argument("-i", "--input", type=Path, required=True)
    parser.add_argument("-o", "--output", type=Path, required=True)
    return parser


def convert_file(input_path, output_path):
    """Прочитать UTF-8, перевести конфигурацию и сохранить TOML."""
    source = input_path.read_text(encoding="utf-8-sig")
    result = translate(source)
    output_path.write_text(result, encoding="utf-8")


def main(argv=None):
    """Выполнить трансляцию; при ошибке вернуть ненулевой код."""
    args = build_parser().parse_args(argv)
    try:
        convert_file(args.input, args.output)
    except (ConfigError, OSError, UnicodeError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    print(f"TOML сохранён: {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
