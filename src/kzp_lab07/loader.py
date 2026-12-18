"""Читання CSV і створення об'єктів Lecture/Practice."""

import csv
from pathlib import Path

from .errors import DataError
from .models import Lecture, Lesson, Practice

REQUIRED = ("subject", "teacher", "day", "period", "room")
DEFAULT_KIND = "лекція"
# Відображення kind → клас: новий підтип додається одним рядком, без if-ланцюжка.
KINDS: dict[str, type[Lesson]] = {"лекція": Lecture, "практика": Practice}


def _int(row: dict[str, str | None], field: str, row_number: int) -> int:
    raw = row.get(field)
    if raw is None or not raw.strip():
        raise DataError(f"Рядок {row_number}: поле {field} не має значення")
    try:
        return int(raw.strip())
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: поле {field} не є цілим числом: {raw!r}") from error


def make_lesson(row: dict[str, str | None], row_number: int) -> Lesson:
    """Перетворює рядок DictReader на об'єкт; помилки – DataError з номером рядка."""
    kind = (row.get("kind") or DEFAULT_KIND).strip().casefold()
    cls = KINDS.get(kind)
    if cls is None:
        raise DataError(f"Рядок {row_number}: невідомий kind: {kind!r}")
    for field in ("subject", "teacher", "day"):
        if not (row.get(field) or "").strip():
            raise DataError(f"Рядок {row_number}: поле {field} порожнє")
    period = _int(row, "period", row_number)
    room = _int(row, "room", row_number)
    try:
        return cls(row["subject"], row["teacher"], row["day"], period, room)  # type: ignore[arg-type]
    except (TypeError, ValueError) as error:
        raise DataError(f"Рядок {row_number}: {error}") from error


def load_lessons(path: Path) -> list[Lesson]:
    """Читає UTF-8 CSV (стовпець kind необов'язковий, типово «лекція»)."""
    try:
        with path.open("r", encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            if reader.fieldnames is None:
                return []
            missing = [field for field in REQUIRED if field not in reader.fieldnames]
            if missing:
                raise DataError(f"Рядок 1: відсутні стовпці: {', '.join(missing)}")
            lessons: list[Lesson] = []
            for row_number, row in enumerate(reader, start=2):
                if None in row:
                    raise DataError(f"Рядок {row_number}: зайві значення поза заголовком")
                lessons.append(make_lesson(row, row_number))
            return lessons
    except OSError as error:
        raise DataError(f"Не вдалося прочитати файл: {path}") from error
    except csv.Error as error:
        raise DataError(f"Пошкоджений CSV у файлі {path}: {error}") from error
