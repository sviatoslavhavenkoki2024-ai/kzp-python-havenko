"""Тести обчислень варіанта 3."""

from kzp_lab06.analysis import (
    duplicates,
    first_and_last,
    lessons_per_teacher,
    make_summary,
    select_by_day,
    unique_rooms,
)


def rec(subject: str, teacher: str, day: str, period: int, room: int) -> dict:
    return {"subject": subject, "teacher": teacher, "day": day, "period": period, "room": room}


RECORDS = [
    rec("КЗП", "Олексів", "Понеділок", 1, 301),
    rec("БД", "Коваль", "Понеділок", 2, 215),
    rec("Архітектура", "Олексів", "Понеділок", 4, 118),
    rec("БД", "Коваль", "Четвер", 4, 214),
    rec("БД", "Коваль", "Четвер", 4, 214),
    rec("Алгоритми, структури", "Гнатюк", "П'ятниця", 8, 305),
]


def test_select_by_day_ignores_case_and_keeps_order() -> None:
    assert [r["period"] for r in select_by_day(RECORDS, " понеділок ")] == [1, 2, 4]


def test_select_by_day_empty_result() -> None:
    assert select_by_day(RECORDS, "Субота") == []


def test_lessons_per_teacher_counts_duplicates_in_sorted_order() -> None:
    result = lessons_per_teacher(RECORDS)
    assert result == {"Гнатюк": 1, "Коваль": 3, "Олексів": 2}
    assert list(result) == ["Гнатюк", "Коваль", "Олексів"]


def test_unique_rooms_is_set_without_duplicates() -> None:
    assert unique_rooms(RECORDS) == {301, 215, 118, 214, 305}


def test_first_and_last_with_tie_uses_subject() -> None:
    first, last = first_and_last(RECORDS)
    assert first["subject"] == "КЗП"
    assert last["period"] == 8
    tie = [rec("Б", "x", "d", 4, 1), rec("А", "x", "d", 4, 2)]
    assert first_and_last(tie)[0]["subject"] == "А"


def test_first_and_last_empty() -> None:
    assert first_and_last([]) == (None, None)


def test_duplicates() -> None:
    assert duplicates(RECORDS) == [("БД", "Четвер", 4)]
    assert duplicates(RECORDS[:3]) == []


def test_make_summary_default_args_and_kwargs() -> None:
    default = make_summary(RECORDS)
    assert default["day"] == "Понеділок"
    assert len(default["selected"]) == 3
    custom = make_summary(RECORDS, "teacher", "room", day="Четвер", teacher="Викладачів")
    assert custom["Викладачів"] == 3
    assert custom["room"] == 5
    assert custom["first"]["room"] == 214


def test_make_summary_empty_input() -> None:
    summary = make_summary([], "teacher")
    assert summary["count"] == 0
    assert summary["per_teacher"] == {}
    assert summary["rooms"] == set()
    assert summary["first"] is None
    assert summary["teacher"] == 0
