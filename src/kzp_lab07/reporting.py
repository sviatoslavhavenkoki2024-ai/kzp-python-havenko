"""Звіт ЛР № 6 + розділ завантаження аудиторій; безпечний запис файлу."""

from __future__ import annotations

import os
from pathlib import Path
from types import TracebackType
from typing import TextIO

from .analysis import (
    duplicates,
    first_and_last,
    lessons_per_teacher,
    make_summary,
    select_by_day,
    unique_rooms,
)
from .models import Lesson


def _lesson(lesson: Lesson | None) -> str:
    return "немає" if lesson is None else str(lesson)


def format_report(lessons: list[Lesson], day: str) -> str:
    """Формує текст: частина ЛР № 6 без змін, потім завантаження аудиторій."""
    selected = select_by_day(lessons, day)
    first, last = first_and_last(selected)
    week_first, week_last = first_and_last(lessons)
    rooms = unique_rooms(lessons)
    dups = duplicates(lessons)
    lines = [
        "Звіт: розклад занять (варіант 3)",
        f"Записів: {len(lessons)}",
        f"Відбір: day = {day}",
        f"Занять у цей день: {len(selected)}",
    ]
    lines += [f"  - {lesson}" for lesson in selected]
    lines.append(f"Перша пара дня: {_lesson(first)}")
    lines.append(f"Остання пара дня: {_lesson(last)}")
    lines.append("Кількість занять за викладачем:")
    lines += [f"  {t}: {n}" for t, n in lessons_per_teacher(lessons).items()]
    lines.append(f"Аудиторії ({len(rooms)}): {', '.join(str(r) for r in sorted(rooms))}")
    lines.append(f"Перша пара тижня: {_lesson(week_first)}")
    lines.append(f"Остання пара тижня: {_lesson(week_last)}")
    lines.append(f"Дублікати (subject, day, period): {len(dups)}")
    lines += [f"  - {subject}, {d}, пара {period}" for subject, d, period in dups]
    lines.append(f"Викладачів: {len({lesson.teacher for lesson in lessons})}")
    lines.append(f"Предметів: {len({lesson.subject for lesson in lessons})}")
    # Нове в ЛР № 7.
    summary = make_summary(lessons)
    kinds: dict[str, int] = {}
    for lesson in lessons:
        kinds[lesson.kind] = kinds.get(lesson.kind, 0) + 1
    lines.append("Види занять: " + ", ".join(f"{k} {n}" for k, n in sorted(kinds.items())))
    lines.append("Завантаження аудиторій (занять; потреба в місцях: макс., сума):")
    lines += [
        f"  {load.room}: {load.lessons}; {load.max_need}, {load.total_need}"
        for load in summary.loads
    ]
    busiest = summary.busiest
    lines.append(
        "Найзавантаженіша аудиторія: "
        + ("немає" if busiest is None else f"{busiest.room} (занять: {busiest.lessons})")
    )
    lines.append(f"Загальна потреба в місцях: {summary.total_need}")
    return "\n".join(lines) + "\n"


class ReportWriter:
    """Контекстний менеджер безпечного запису: пише в тимчасовий файл і замінює
    цільовий лише після успішного виходу з блоку; при винятку файл закривається,
    а тимчасовий видаляється, тож старий звіт не псується.
    """

    def __init__(self, path: Path) -> None:
        self.path = path
        self._tmp = path.with_name(path.name + ".tmp")
        self._file: TextIO | None = None

    @property
    def closed(self) -> bool:
        """Чи закрито файл (для тестів)."""
        return self._file is None or self._file.closed

    def __enter__(self) -> TextIO:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._file = self._tmp.open("w", encoding="utf-8", newline="\n")
        return self._file

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        assert self._file is not None
        self._file.close()
        if exc_type is None:
            os.replace(self._tmp, self.path)
        else:
            self._tmp.unlink(missing_ok=True)
        # None → виняток не поглинається.


def write_report(path: Path, text: str) -> None:
    """Записує звіт у UTF-8 через :class:`ReportWriter`."""
    with ReportWriter(path) as target:
        target.write(text)
