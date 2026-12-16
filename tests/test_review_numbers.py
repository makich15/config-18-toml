"""Проверяет экспорт отдельных чисел из файла CFG."""

from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import tomllib
import unittest


class ReviewNumbersTest(unittest.TestCase):
    """Проверяет запуск команды и итоговый файл."""

    def test_number_lines_without_marker(self):
        """Экспортирует числа, дописанные в произвольный CFG."""
        example = Path("examples/network.cfg")
        self.check_output(example.read_text(encoding="utf-8").rstrip() + "\n")

    def test_replaced_numbers(self):
        """Записывает введённые числа после остальных полей TOML."""
        source = Path("examples/review.cfg").read_text(encoding="utf-8")
        source = source.partition("Числа для TOML\n")[0] + "Числа для TOML\n"
        self.check_output(source)

    def check_output(self, source):
        """Проверяет последние два поля записанного файла."""
        with TemporaryDirectory() as directory:
            input_path = Path(directory) / "review.cfg"
            output = Path(directory) / "output.toml"
            input_path.write_text(source + "35\n-91.25\n", encoding="utf-8")
            subprocess.run(
                [sys.executable, "src/tool.py", "--input",
                 str(input_path), "--output", str(output)],
                check=True,
            )
            with output.open("rb") as stream:
                fields = tomllib.load(stream)
        self.assertEqual(list(fields.items())[-2:],
                         [("number_1", 35), ("number_2", -91.25)])
