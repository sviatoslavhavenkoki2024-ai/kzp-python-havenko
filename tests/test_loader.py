"""Тести читання й перевірки CSV."""

import pytest

from kzp_lab06.errors import DataError
from kzp_lab06.loader import load_records, parse_row
from tests.conftest import HEADER


def test_valid_records_have_types(write_csv) -> None:
    path = write_csv(HEADER + '"Алгоритми, структури даних", Гнатюк Р. В. ,П\'ятниця,8,305\n')
    [record] = load_records(path)
    assert record == {
        "subject": "Алгоритми, структури даних",
        "teacher": "Гнатюк Р. В.",
        "day": "П'ятниця",
        "period": 8,
        "room": 305,
    }
    assert isinstance(record["period"], int)


def test_empty_file_and_header_only_give_empty_list(write_csv) -> None:
    assert load_records(write_csv("")) == []
    assert load_records(write_csv(HEADER)) == []


def test_duplicates_are_kept_by_loader(write_csv) -> None:
    line = "БД,Коваль,Четвер,4,214\n"
    assert len(load_records(write_csv(HEADER + line + line))) == 2


def test_bad_number_reports_row_field_and_cause(write_csv) -> None:
    path = write_csv(HEADER + "БД,Коваль,Четвер,4,214\nФізика,Гнатюк,П'ятниця,abc,1\n")
    with pytest.raises(DataError, match=r"Рядок 3: поле period не є цілим числом") as info:
        load_records(path)
    assert isinstance(info.value.__cause__, ValueError)


@pytest.mark.parametrize(
    ("line", "message"),
    [
        ("БД,Коваль,Четвер,0,214", "period має бути в межах 1..8: 0"),
        ("БД,Коваль,Четвер,9,214", "period має бути в межах 1..8: 9"),
        ("БД,Коваль,Четвер,1,-5", "room має бути більшим за 0: -5"),
        ("БД,,Четвер,1,5", "поле teacher порожнє"),
        ("БД,Коваль,Четвер,1", "поле room не має значення"),
        ("БД,Коваль,Четвер,1,5,зайве", "зайві значення"),
    ],
)
def test_invalid_values(write_csv, line: str, message: str) -> None:
    with pytest.raises(DataError, match=message):
        load_records(write_csv(HEADER + line + "\n"))


def test_boundary_periods_are_valid() -> None:
    assert parse_row({"subject": "A", "teacher": "B", "day": "C", "period": "1", "room": "1"}, 2)
    assert parse_row({"subject": "A", "teacher": "B", "day": "C", "period": "8", "room": "1"}, 2)


def test_missing_column(write_csv) -> None:
    with pytest.raises(DataError, match="відсутні стовпці: room"):
        load_records(write_csv("subject,teacher,day,period\nA,B,C,1\n"))


def test_missing_file_is_data_error(tmp_path) -> None:
    with pytest.raises(DataError, match="Не вдалося прочитати файл") as info:
        load_records(tmp_path / "nope.csv")
    assert isinstance(info.value.__cause__, OSError)
