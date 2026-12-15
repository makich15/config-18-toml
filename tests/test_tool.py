"""Проверки грамматики, вычисления и записи TOML."""

from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import tomllib
import unittest

from lark.exceptions import LarkError

from tool import translate


class TranslatorTest(unittest.TestCase):
    """Проверяет преобразование значений и ошибки входного файла."""

    def test_comments_arrays_and_forward_references(self):
        """Вложенные ссылки подставляются после разбора всех объявлений."""
        source = """
        :: Комментарий
        [?(variable_1), [?(variable_2), []]]
        |# Многострочный
        комментарий #|
        (def variable_1 91)
        (def variable_2 47)
        """
        result = tomllib.loads(translate(source))
        self.assertEqual(
            list(result), ["_result_1", "variable_1", "variable_2"]
        )
        self.assertEqual(result["_result_1"], [91, [47, []]])
        self.assertEqual(result["variable_1"], 91)
        self.assertEqual(result["variable_2"], 47)

    def test_named_and_direct_outputs(self):
        """Проверяет отдельные числовые выражения и именованные ссылки."""
        source = "(def Sample_2 [4, 9]) ?(Sample_2) 12"
        output = tomllib.loads(translate(source))
        self.assertEqual(output, {"_result_2": 12, "Sample_2": [4, 9]})

    def test_rejects_invalid_syntax(self):
        """Ноль, ведущий ноль и недопустимое имя вызывают ошибки."""
        invalid = ("0", "01", "(def _bad 2)", "[1,]", "[] #|", "(defName 2)")
        for source in invalid:
            with self.subTest(source=source), self.assertRaises(LarkError):
                translate(source)

    def test_rejects_invalid_definitions(self):
        """Неизвестные имена, циклы и дубликаты вызывают ошибки."""
        invalid = (
            "?(missing)",
            "(def foo [?(bar)]) (def bar ?(foo))",
            "(def foo 2) (def foo 3)",
        )
        for source in invalid:
            with self.subTest(source=source), self.assertRaises(ValueError):
                translate(source)

    def test_cli_writes_output(self):
        """CLI берёт исходник из stdin и записывает результат в файл."""
        with TemporaryDirectory() as directory:
            output = Path(directory) / "result.toml"
            subprocess.run(
                [sys.executable, "src/tool.py", "--output", str(output)],
                input="(def Check 58)",
                text=True,
                check=True,
            )
            with output.open("rb") as stream:
                self.assertEqual(tomllib.load(stream), {"Check": 58})


if __name__ == "__main__":
    unittest.main()
