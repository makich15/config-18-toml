"""Разбор учебного языка по грамматике Lark."""

from dataclasses import dataclass
from pathlib import Path

from lark import Lark, Transformer


@dataclass(frozen=True)
class Reference:
    """Ссылка на объявленную константу."""

    name: str


@dataclass(frozen=True)
class Definition:
    """Имя константы и выражение, задающее её значение."""

    name: str
    value: object


class ConfigTransformer(Transformer):
    """Преобразует дерево разбора в выражения и объявления."""

    def start(self, items):
        """Сохраняет порядок инструкций."""
        return items

    def definition(self, items):
        """Возвращает объявление константы."""
        name, value = items
        return Definition(str(name), value)

    def number(self, items):
        """Преобразует числовой токен в целое число."""
        return int(items[0])

    def array(self, items):
        """Собирает значения массива."""
        return items

    def reference(self, items):
        """Возвращает ссылку для последующего вычисления."""
        return Reference(str(items[0]))


PARSER = Lark.open(
    str(Path(__file__).with_name("grammar.lark")),
    parser="lalr",
    maybe_placeholders=False,
    transformer=ConfigTransformer(),
)


def parse(text):
    """Разбирает исходный текст."""
    return PARSER.parse(text)
