"""Преобразует учебный конфигурационный язык в TOML."""

import argparse
import sys
from pathlib import Path

from lark.exceptions import LarkError

from model import evaluate
from parser import parse
from review_numbers import add_numbers, split_numbers


def format_value(value):
    """Форматирует целое число или массив по правилам TOML."""
    if isinstance(value, list):
        return "[" + ", ".join(map(format_value, value)) + "]"
    return str(value)


def translate(text, *, trailing=False):
    """Возвращает TOML для исходного текста."""
    config, numbers = split_numbers(text, "::", trailing=trailing)
    fields = add_numbers(evaluate(parse(config)), numbers)
    return "".join(
        f"{name} = {format_value(value)}\n" for name, value in fields.items()
    )


def main():
    """Читает стандартный ввод и записывает TOML по указанному пути."""
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--input", type=Path, help="входной файл CFG")
    cli.add_argument("-o", "--output", required=True, type=Path)
    args = cli.parse_args()
    try:
        source = (args.input.read_text(encoding="utf-8")
                  if args.input else sys.stdin.read())
        text = translate(source, trailing=True)
        args.output.write_text(text, encoding="utf-8")
    except (LarkError, OSError, ValueError, RecursionError) as error:
        print(f"ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
