"""Форматування й запис детермінованого текстового звіту."""

from pathlib import Path

from .loader import Record


def _lesson(record: Record | None) -> str:
    if record is None:
        return "немає"
    return (
        f"пара {record['period']} – {record['subject']} "
        f"({record['teacher']}, {record['day']}, ауд. {record['room']})"
    )


def format_report(summary: dict[str, object]) -> str:
    """Перетворює підсумок на текст із фіксованим порядком рядків і ключів."""
    selected: list[Record] = summary["selected"]  # type: ignore[assignment]
    per_teacher: dict[str, int] = summary["per_teacher"]  # type: ignore[assignment]
    rooms: set[int] = summary["rooms"]  # type: ignore[assignment]
    week_first, week_last = summary["week_first_last"]  # type: ignore[misc]
    dups: list[tuple[str, str, int]] = summary["duplicates"]  # type: ignore[assignment]
    lines = [
        "Звіт: розклад занять (варіант 3)",
        f"Записів: {summary['count']}",
        f"Відбір: day = {summary['day']}",
        f"Занять у цей день: {len(selected)}",
    ]
    lines += [f"  - {_lesson(record)}" for record in selected]
    lines.append(f"Перша пара дня: {_lesson(summary['first'])}")  # type: ignore[arg-type]
    lines.append(f"Остання пара дня: {_lesson(summary['last'])}")  # type: ignore[arg-type]
    lines.append("Кількість занять за викладачем:")
    lines += [f"  {teacher}: {count}" for teacher, count in per_teacher.items()]
    lines.append(f"Аудиторії ({len(rooms)}): {', '.join(str(room) for room in sorted(rooms))}")
    lines.append(f"Перша пара тижня: {_lesson(week_first)}")
    lines.append(f"Остання пара тижня: {_lesson(week_last)}")
    lines.append(f"Дублікати (subject, day, period): {len(dups)}")
    lines += [f"  - {subject}, {day}, пара {period}" for subject, day, period in dups]
    for label in ("Викладачів", "Предметів"):
        if label in summary:
            lines.append(f"{label}: {summary[label]}")
    return "\n".join(lines) + "\n"


def write_report(path: Path, text: str) -> None:
    """Створює каталог і записує звіт у UTF-8 з роздільником рядків LF."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as target:
        target.write(text)
