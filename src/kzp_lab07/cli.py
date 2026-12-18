"""Командний рядок: kzp-oop-report INPUT_CSV OUTPUT_REPORT [--day ДЕНЬ]."""

import argparse
import sys
from pathlib import Path

from . import __version__
from .analysis import DEFAULT_DAY
from .errors import DataError
from .loader import load_lessons
from .reporting import format_report, write_report

EXIT_OK = 0
EXIT_DATA_ERROR = 2


def _use_utf8() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
        except (AttributeError, ValueError):
            pass


def build_parser() -> argparse.ArgumentParser:
    """Описує аргументи CLI."""
    parser = argparse.ArgumentParser(
        prog="kzp-oop-report", description="Об'єктний звіт за CSV-розкладом (варіант 3)"
    )
    parser.add_argument("input_csv", type=Path, help="вхідний CSV (UTF-8)")
    parser.add_argument("output_report", type=Path, help="файл текстового звіту")
    parser.add_argument("--day", default=DEFAULT_DAY, help=f"день відбору (типово {DEFAULT_DAY})")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Читає CSV у об'єкти, записує звіт; 0 – успіх, 2 – помилка даних."""
    _use_utf8()
    args = build_parser().parse_args(argv)
    try:
        lessons = load_lessons(args.input_csv)
        text = format_report(lessons, args.day)
        write_report(args.output_report, text)
    except DataError as error:
        print(f"Помилка даних: {error}", file=sys.stderr)
        return EXIT_DATA_ERROR
    print(text, end="")
    print(f"Звіт записано: {args.output_report}")
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
