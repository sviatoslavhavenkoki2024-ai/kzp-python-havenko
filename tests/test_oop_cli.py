"""ЛР № 7: loader об'єктів, сумісність звіту, CLI і контекстний менеджер."""

from pathlib import Path

import pytest

from kzp_lab06.cli import main as main_v6
from kzp_lab07.cli import EXIT_DATA_ERROR, EXIT_OK, main
from kzp_lab07.errors import DataError
from kzp_lab07.loader import load_lessons
from kzp_lab07.models import Lecture, Practice
from kzp_lab07.reporting import ReportWriter, format_report

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "input.csv"
DATA_V1 = ROOT / "data" / "input-v1.csv"
HEADER = "subject,teacher,day,period,room,kind\n"

NEW_SECTION = """Види занять: лекція 4, практика 4
Завантаження аудиторій (занять; потреба в місцях: макс., сума):
  112: 1; 16, 16
  118: 1; 60, 60
  214: 3; 16, 48
  215: 1; 60, 60
  301: 1; 60, 60
  305: 1; 60, 60
Найзавантаженіша аудиторія: 214 (занять: 3)
Загальна потреба в місцях: 304
"""


def test_loader_builds_subtypes() -> None:
    lessons = load_lessons(DATA)
    assert len(lessons) == 8
    assert [type(x) for x in lessons[:4]] == [Lecture, Lecture, Lecture, Practice]
    assert lessons[4] == lessons[5]  # дублікат


def test_kind_column_is_optional() -> None:
    lessons = load_lessons(DATA_V1)
    assert all(type(x) is Lecture for x in lessons)


def test_empty_input(write_csv) -> None:
    assert load_lessons(write_csv("")) == []
    assert load_lessons(write_csv(HEADER)) == []
    text = format_report([], "Понеділок")
    assert "Записів: 0" in text
    assert "Найзавантаженіша аудиторія: немає" in text
    assert "Загальна потреба в місцях: 0" in text


@pytest.mark.parametrize(
    ("line", "message"),
    [
        ("БД,Коваль,Пн,9,214,лекція", r"Рядок 2: поле period має бути в межах 1\.\.8: 9"),
        ("БД,Коваль,Пн,x,214,лекція", "Рядок 2: поле period не є цілим числом"),
        ("БД,Коваль,Пн,1,0,практика", "Рядок 2: поле room має бути більшим за 0"),
        ("БД,,Пн,1,5,лекція", "Рядок 2: поле teacher порожнє"),
        ("БД,Коваль,Пн,1,5,семінар", "Рядок 2: невідомий kind"),
        ("БД,Коваль,Пн,1", "Рядок 2: поле room не має значення"),
    ],
)
def test_bad_rows(write_csv, line: str, message: str) -> None:
    with pytest.raises(DataError, match=message):
        load_lessons(write_csv(HEADER + line + "\n"))


def test_invariant_error_keeps_cause(write_csv) -> None:
    with pytest.raises(DataError) as info:
        load_lessons(write_csv(HEADER + "БД,Коваль,Пн,0,5,лекція\n"))
    assert isinstance(info.value.__cause__, ValueError)


def test_report_compatible_with_lab06(tmp_path: Path) -> None:
    old = tmp_path / "v6.txt"
    new = tmp_path / "v7.txt"
    assert main_v6([str(DATA), str(old)]) == EXIT_OK
    assert main([str(DATA), str(new)]) == EXIT_OK
    old_text = old.read_text(encoding="utf-8")
    new_text = new.read_text(encoding="utf-8")
    assert new_text == old_text + NEW_SECTION


def test_cli_error_code(write_csv, tmp_path: Path, capsys) -> None:
    bad = write_csv(HEADER + "БД,Коваль,Пн,1,5,семінар\n")
    out = tmp_path / "r.txt"
    assert main([str(bad), str(out)]) == EXIT_DATA_ERROR
    assert "невідомий kind" in capsys.readouterr().err
    assert not out.exists()


def test_report_writer_replaces_only_on_success(tmp_path: Path) -> None:
    path = tmp_path / "sub" / "r.txt"
    with ReportWriter(path) as f:
        f.write("перший\n")
    assert path.read_text(encoding="utf-8") == "перший\n"

    writer = ReportWriter(path)
    with pytest.raises(RuntimeError):
        with writer as f:
            f.write("частково")
            raise RuntimeError("збій")
    assert writer.closed
    assert path.read_text(encoding="utf-8") == "перший\n"
    assert not (tmp_path / "sub" / "r.txt.tmp").exists()
