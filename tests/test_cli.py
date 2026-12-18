"""Тести звіту й командного рядка."""

from pathlib import Path

import pytest

from kzp_lab06.analysis import make_summary
from kzp_lab06.cli import EXIT_DATA_ERROR, EXIT_OK, main
from kzp_lab06.reporting import format_report, write_report
from tests.conftest import HEADER

DATA = Path(__file__).resolve().parent.parent / "data" / "input.csv"

EXPECTED = """Звіт: розклад занять (варіант 3)
Записів: 8
Відбір: day = Понеділок
Занять у цей день: 3
  - пара 1 – Кросплатформні засоби програмування (Олексів М. В., Понеділок, ауд. 301)
  - пара 2 – Бази даних (Коваль І. П., Понеділок, ауд. 215)
  - пара 4 – Архітектура комп'ютера (Олексів М. В., Понеділок, ауд. 118)
Перша пара дня: пара 1 – Кросплатформні засоби програмування (Олексів М. В., Понеділок, ауд. 301)
Остання пара дня: пара 4 – Архітектура комп'ютера (Олексів М. В., Понеділок, ауд. 118)
Кількість занять за викладачем:
  Гнатюк Р. В.: 1
  Коваль І. П.: 3
  Олексів М. В.: 3
  Ткач О. С.: 1
Аудиторії (6): 112, 118, 214, 215, 301, 305
Перша пара тижня: пара 1 – Кросплатформні засоби програмування (Олексів М. В., Понеділок, ауд. 301)
Остання пара тижня: пара 8 – Алгоритми, структури даних (Гнатюк Р. В., П'ятниця, ауд. 305)
Дублікати (subject, day, period): 1
  - Бази даних, Четвер, пара 4
Викладачів: 4
Предметів: 5
"""


def test_cli_writes_expected_report(tmp_path: Path) -> None:
    output = tmp_path / "reports" / "summary.txt"
    assert main([str(DATA), str(output)]) == EXIT_OK
    assert output.read_text(encoding="utf-8") == EXPECTED
    assert b"\r\n" not in output.read_bytes()


def test_cli_data_error_returns_2(write_csv, tmp_path: Path, capsys) -> None:
    bad = write_csv(HEADER + "БД,Коваль,Четвер,x,214\n")
    output = tmp_path / "out.txt"
    assert main([str(bad), str(output)]) == EXIT_DATA_ERROR
    assert "Рядок 2" in capsys.readouterr().err
    assert not output.exists()


def test_cli_day_with_no_lessons(tmp_path: Path) -> None:
    output = tmp_path / "s.txt"
    assert main([str(DATA), str(output), "--day", "Субота"]) == EXIT_OK
    text = output.read_text(encoding="utf-8")
    assert "Занять у цей день: 0" in text
    assert "Перша пара дня: немає" in text


def test_cli_version(capsys) -> None:
    with pytest.raises(SystemExit) as info:
        main(["--version"])
    assert info.value.code == 0
    assert "0.1.0" in capsys.readouterr().out


def test_report_is_deterministic_and_written(tmp_path: Path) -> None:
    records = [
        {"subject": "Б", "teacher": "Я", "day": "Пн", "period": 2, "room": 9},
        {"subject": "А", "teacher": "А", "day": "Пн", "period": 1, "room": 3},
        {"subject": "В", "teacher": "Ю", "day": "Вт", "period": 3, "room": 5},
    ]
    text = format_report(make_summary(records, day="Пн"))
    reversed_text = format_report(make_summary(list(reversed(records)), day="Пн"))

    # Порядок входу впливає лише на перелік занять дня; агрегати й множини – стабільні.
    def aggregates(t: str) -> list[str]:
        return [line for line in t.splitlines() if not line.startswith("  - пара")]

    assert aggregates(text) == aggregates(reversed_text)
    assert text == format_report(make_summary(records, day="Пн"))
    assert "Аудиторії (3): 3, 5, 9" in text
    assert "  Ю: 1\n  Я: 1" in text
    path = tmp_path / "deep" / "r.txt"
    write_report(path, text)
    assert path.read_text(encoding="utf-8") == text
