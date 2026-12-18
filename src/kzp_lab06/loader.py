"""Читання CSV розкладу й перетворення рядків на типізовані записи."""

import csv
from pathlib import Path

from .errors import DataError

FIELDS = ("subject", "teacher", "day", "period", "room")
TEXT_FIELDS = ("subject", "teacher", "day")
MIN_PERIOD = 1
MAX_PERIOD = 8

Record = dict[str, str | int]


def _parse_int(row: dict[str, str | None], field: str, row_number: int) -> int:
    """Перетворює поле на ціле число; помилку повідомляє з номером рядка й назвою поля."""
    raw = row.get(field)
    if raw is None or not raw.strip():
        raise DataError(f"Рядок {row_number}: поле {field} не має значення")
    try:
        return int(raw.strip())
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: поле {field} не є цілим числом: {raw!r}") from error


def parse_row(row: dict[str, str | None], row_number: int) -> Record:
    """Перевіряє один рядок DictReader і повертає запис із типами str та int."""
    record: Record = {}
    for field in TEXT_FIELDS:
        value = (row.get(field) or "").strip()
        if not value:
            raise DataError(f"Рядок {row_number}: поле {field} порожнє")
        record[field] = value
    period = _parse_int(row, "period", row_number)
    if not MIN_PERIOD <= period <= MAX_PERIOD:
        raise DataError(
            f"Рядок {row_number}: поле period має бути в межах {MIN_PERIOD}..{MAX_PERIOD}: {period}"
        )
    room = _parse_int(row, "room", row_number)
    if room <= 0:
        raise DataError(f"Рядок {row_number}: поле room має бути більшим за 0: {room}")
    record["period"] = period
    record["room"] = room
    return record


def load_records(path: Path) -> list[Record]:
    """Читає UTF-8 CSV із заголовком subject,teacher,day,period,room.

    Порожній файл або файл лише із заголовком дає порожній список.
    """
    try:
        with path.open("r", encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            if reader.fieldnames is None:
                return []
            missing = [field for field in FIELDS if field not in reader.fieldnames]
            if missing:
                raise DataError(f"Рядок 1: відсутні стовпці: {', '.join(missing)}")
            records: list[Record] = []
            for row_number, row in enumerate(reader, start=2):
                if None in row:
                    raise DataError(f"Рядок {row_number}: зайві значення поза заголовком")
                records.append(parse_row(row, row_number))
            return records
    except OSError as error:
        raise DataError(f"Не вдалося прочитати файл: {path}") from error
    except csv.Error as error:
        raise DataError(f"Пошкоджений CSV у файлі {path}: {error}") from error
