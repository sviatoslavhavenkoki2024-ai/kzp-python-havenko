"""Обчислення над будь-якими об'єктами зі спільним контрактом (без перевірок підтипу)."""

from collections import Counter
from collections.abc import Iterable, Sequence

from .models import Lesson, ReportSummary, RoomLoad, RoomNeeding

DEFAULT_DAY = "Понеділок"


def select_by_day(lessons: Iterable[Lesson], day: str) -> list[Lesson]:
    """Заняття заданого дня (без урахування регістру) у порядку входу."""
    wanted = day.strip().casefold()
    return [lesson for lesson in lessons if lesson.day.casefold() == wanted]


def lessons_per_teacher(lessons: Sequence[Lesson]) -> dict[str, int]:
    """Словник «викладач → кількість занять» у алфавітному порядку ключів."""
    counts = Counter(lesson.teacher for lesson in lessons)
    return {teacher: counts[teacher] for teacher in sorted(counts)}


def unique_rooms(lessons: Iterable[RoomNeeding]) -> set[int]:
    """Множина аудиторій."""
    return {lesson.room for lesson in lessons}


def first_and_last(lessons: Sequence[Lesson]) -> tuple[Lesson | None, Lesson | None]:
    """Перша й остання пара за ключем (period, subject)."""
    if not lessons:
        return None, None
    return min(lessons, key=lambda x: x.sort_key), max(lessons, key=lambda x: x.sort_key)


def duplicates(lessons: Sequence[Lesson]) -> list[tuple[str, str, int]]:
    """Ключі (subject, day, period), що повторюються, у відсортованому порядку."""
    counts = Counter((lesson.subject, lesson.day, lesson.period) for lesson in lessons)
    return sorted(key for key, count in counts.items() if count > 1)


def room_loads(items: Iterable[RoomNeeding]) -> tuple[RoomLoad, ...]:
    """Завантаження аудиторій; працює з будь-яким об'єктом, що має room і room_need()."""
    needs: dict[int, list[int]] = {}
    for item in items:
        needs.setdefault(item.room, []).append(item.room_need())
    return tuple(
        RoomLoad(room=room, lessons=len(values), max_need=max(values), total_need=sum(values))
        for room, values in sorted(needs.items())
    )


def make_summary(lessons: Sequence[RoomNeeding]) -> ReportSummary:
    """Незмінний підсумок завантаження аудиторій."""
    return ReportSummary(count=len(lessons), loads=room_loads(lessons))
