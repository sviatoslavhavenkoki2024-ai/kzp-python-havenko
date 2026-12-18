"""Обчислення варіанта 3: відбір за днем, кількість за викладачем, аудиторії, перша/остання пара."""

from collections import Counter
from collections.abc import Iterable

from .loader import Record

DEFAULT_DAY = "Понеділок"


def select_by_day(records: Iterable[Record], day: str) -> list[Record]:
    """Повертає заняття заданого дня (без урахування регістру) у порядку входу."""
    wanted = day.strip().casefold()
    return [record for record in records if str(record["day"]).casefold() == wanted]


def lessons_per_teacher(records: list[Record]) -> dict[str, int]:
    """Словник «викладач → кількість занять», ключі в алфавітному порядку."""
    teachers = {str(record["teacher"]) for record in records}
    return {
        teacher: sum(1 for record in records if record["teacher"] == teacher)
        for teacher in sorted(teachers)
    }


def unique_rooms(records: Iterable[Record]) -> set[int]:
    """Множина аудиторій (повтори прибираються)."""
    return {int(record["room"]) for record in records}


def first_and_last(records: list[Record]) -> tuple[Record | None, Record | None]:
    """Перша й остання пара: мінімум і максимум за (period, subject); для порожнього – None."""
    if not records:
        return None, None

    def key(record: Record) -> tuple[int, str]:
        return int(record["period"]), str(record["subject"])

    return min(records, key=key), max(records, key=key)


def duplicates(records: list[Record]) -> list[tuple[str, str, int]]:
    """Ключі (subject, day, period), що трапляються більше одного разу, у відсортованому порядку."""
    counts = Counter(
        (str(record["subject"]), str(record["day"]), int(record["period"])) for record in records
    )
    return sorted(key for key, count in counts.items() if count > 1)


def make_summary(
    records: list[Record],
    *fields: str,
    day: str = DEFAULT_DAY,
    **labels: str,
) -> dict[str, object]:
    """Формує підсумок для звіту.

    ``*fields`` – назви полів, для яких рахується кількість унікальних значень;
    ``day`` – день відбору (типово «Понеділок»); ``**labels`` – підписи для полів
    (наприклад, ``teacher="Викладачів"``).
    """
    selected = select_by_day(records, day)
    first, last = first_and_last(selected)
    summary: dict[str, object] = {
        "count": len(records),
        "day": day,
        "selected": selected,
        "per_teacher": lessons_per_teacher(records),
        "rooms": unique_rooms(records),
        "first": first,
        "last": last,
        "week_first_last": first_and_last(records),
        "duplicates": duplicates(records),
    }
    for field in fields:
        summary[labels.get(field, field)] = len({record[field] for record in records})
    return summary
