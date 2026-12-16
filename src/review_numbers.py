"""Читает отдельные числа из раздела проверки в файле CFG."""

import math
import re

SECTION = "Числа для TOML"
NUMBER = re.compile(r"[+-]?[0-9]+(?:\.[0-9]+)?")


def read_number(line):
    """Преобразует строку в целое или конечное дробное число."""
    if not NUMBER.fullmatch(line):
        raise ValueError(f"ожидалось число, получено {line!r}")
    if "." not in line:
        return int(line)
    value = float(line)
    if not math.isfinite(value):
        raise ValueError(f"число вне допустимого диапазона: {line}")
    return value


def split_trailing_numbers(source):
    """Отделяет числа, дописанные в конце CFG отдельными строками."""
    lines = source.splitlines(keepends=True)
    numbers = []
    while lines:
        field = lines[-1].strip()
        if field:
            if not NUMBER.fullmatch(field):
                break
            numbers.append(read_number(field))
        lines.pop()
    return "".join(lines), list(reversed(numbers))


def split_numbers(source, comment, *, trailing=False):
    """Отделяет числа после отметки от исходного текста варианта."""
    marker = f"{comment} {SECTION}"
    config = []
    numbers = []
    in_section = False
    for line in source.splitlines(keepends=True):
        field = line.strip()
        if in_section:
            value = field.split(comment, 1)[0].strip()
            if value:
                numbers.append(read_number(value))
        elif field == marker:
            in_section = True
        else:
            config.append(line)
    if trailing and not in_section:
        return split_trailing_numbers(source)
    return "".join(config), numbers


def add_numbers(fields, numbers):
    """Добавляет числа в конец вывода, сохраняя уже занятые имена."""
    index = 1
    for number in numbers:
        while f"number_{index}" in fields:
            index += 1
        fields[f"number_{index}"] = number
        index += 1
    return fields
