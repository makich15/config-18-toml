"""Вычисление выражений и проверка ссылок на константы."""

from parser import Definition, Reference


class Evaluator:
    """Разрешает ссылки вперёд и выявляет циклы."""

    def __init__(self, definitions):
        """Запоминает объявления для одного входного документа."""
        self.definitions = definitions
        self.resolved = {}
        self.active = set()

    def resolve(self, name):
        """Возвращает вычисленное значение именованной константы."""
        if name in self.resolved:
            return self.resolved[name]
        if name in self.active:
            raise ValueError(f"циклическая ссылка на константу {name}")
        if name not in self.definitions:
            raise ValueError(f"неизвестная константа {name}")
        self.active.add(name)
        try:
            value = self.evaluate(self.definitions[name])
            self.resolved[name] = value
            return value
        finally:
            self.active.remove(name)

    def evaluate(self, value):
        """Вычисляет ссылки в выражении, включая вложенные массивы."""
        if isinstance(value, Reference):
            return self.resolve(value.name)
        if isinstance(value, list):
            return [self.evaluate(item) for item in value]
        return value


def split_statements(statements):
    """Собирает объявления и сохраняет порядок прочих выражений."""
    definitions = {}
    expressions = []
    for statement in statements:
        if isinstance(statement, Definition):
            if statement.name in definitions:
                raise ValueError(f"повторное объявление {statement.name}")
            definitions[statement.name] = statement.value
        else:
            expressions.append(statement)
    return definitions, expressions


def evaluate(statements):
    """Возвращает основной вывод и именованные значения констант."""
    definitions, expressions = split_statements(statements)
    evaluator = Evaluator(definitions)
    result = {}
    for index, expression in enumerate(expressions, start=1):
        if isinstance(expression, Reference):
            evaluator.resolve(expression.name)
        else:
            result[f"_result_{index}"] = evaluator.evaluate(expression)
    for name in definitions:
        result[name] = evaluator.resolve(name)
    return result
