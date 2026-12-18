"""ЛР № 7: властивості, спеціальні методи, підтипи, протокол, dataclass."""

import dataclasses

import pytest

from kzp_lab07.analysis import room_loads, unique_rooms
from kzp_lab07.models import (
    Lecture,
    Lesson,
    Practice,
    ReportSummary,
    RoomLoad,
    RoomNeeding,
)


def lecture(**changes) -> Lecture:
    data = {"subject": "БД", "teacher": "Коваль", "day": "Пн", "period": 2, "room": 215}
    data.update(changes)
    return Lecture(**data)


def test_init_normalizes_text() -> None:
    lesson = Lecture(" БД ", " Коваль ", " Пн ", 2, 215)
    assert (lesson.subject, lesson.teacher, lesson.day) == ("БД", "Коваль", "Пн")


def test_setter_accepts_valid_and_boundary_values() -> None:
    lesson = lecture()
    lesson.period = 1
    assert lesson.period == 1
    lesson.period = 8
    assert lesson.period == 8
    lesson.room = 1
    assert lesson.room == 1
    # Значення зберігається у внутрішньому полі.
    assert lesson._period == 8


@pytest.mark.parametrize("value", [0, 9, -1])
def test_period_setter_rejects_out_of_range(value: int) -> None:
    lesson = lecture()
    with pytest.raises(ValueError, match="period"):
        lesson.period = value
    assert lesson.period == 2  # стан не змінився


def test_room_setter_rejects_zero_and_wrong_type() -> None:
    lesson = lecture()
    with pytest.raises(ValueError, match="room"):
        lesson.room = 0
    with pytest.raises(TypeError):
        lesson.room = "215"  # type: ignore[assignment]
    with pytest.raises(TypeError):
        lesson.period = True  # type: ignore[assignment]


def test_text_setter_rejects_blank() -> None:
    with pytest.raises(ValueError, match="teacher"):
        lecture(teacher="   ")


def test_str_and_repr() -> None:
    lesson = lecture()
    assert str(lesson) == "пара 2 – БД (Коваль, Пн, ауд. 215)"
    assert repr(lesson) == ("Lecture(subject='БД', teacher='Коваль', day='Пн', period=2, room=215)")


def test_equality_and_not_implemented() -> None:
    assert lecture() == lecture()
    assert lecture() != lecture(room=216)
    # Однакові поля, але різні підтипи – не рівні.
    assert lecture() != Practice("БД", "Коваль", "Пн", 2, 215)
    assert lecture().__eq__("БД") is NotImplemented
    assert lecture() != "БД"


def test_mutable_lesson_is_unhashable() -> None:
    with pytest.raises(TypeError):
        hash(lecture())


def test_sort_key_orders_by_period_then_subject() -> None:
    items = [
        lecture(period=3, subject="Б"),
        lecture(period=1, subject="Я"),
        lecture(period=3, subject="А"),
    ]
    assert [(x.period, x.subject) for x in sorted(items, key=lambda x: x.sort_key)] == [
        (1, "Я"),
        (3, "А"),
        (3, "Б"),
    ]


def test_subtypes_have_different_room_need() -> None:
    assert lecture().room_need() == 60
    assert Practice("БД", "Коваль", "Пн", 2, 214).room_need() == 16
    assert (Lecture.kind, Practice.kind) == ("лекція", "практика")
    assert isinstance(lecture(), Lesson)
    with pytest.raises(NotImplementedError):
        Lesson("A", "B", "C", 1, 1).room_need()


def test_protocol_and_duck_typing() -> None:
    class Hall:
        """Не нащадок Lesson, але відповідає контракту."""

        room = 500

        def room_need(self) -> int:
            return 120

    assert isinstance(lecture(), RoomNeeding)
    assert isinstance(Hall(), RoomNeeding)
    loads = room_loads([lecture(room=500), Hall()])
    assert loads == (RoomLoad(room=500, lessons=2, max_need=120, total_need=180),)
    assert unique_rooms([Hall()]) == {500}


def test_frozen_dataclasses() -> None:
    load = RoomLoad(room=214, lessons=3, max_need=16, total_need=48)
    assert load == RoomLoad(214, 3, 16, 48)
    assert hash(load) == hash(RoomLoad(214, 3, 16, 48))
    with pytest.raises(dataclasses.FrozenInstanceError):
        load.lessons = 4  # type: ignore[misc]
    summary = ReportSummary(count=2, loads=(load, RoomLoad(112, 1, 16, 16)))
    assert summary.total_need == 64
    assert summary.busiest == load
    assert ReportSummary(0, ()).busiest is None
    assert ReportSummary(0, ()).total_need == 0


def test_room_loads_polymorphic_and_sorted() -> None:
    lessons = [
        Practice("A", "T", "Пн", 1, 214),
        lecture(room=112),
        Practice("B", "T", "Вт", 2, 214),
    ]
    assert room_loads(lessons) == (
        RoomLoad(112, 1, 60, 60),
        RoomLoad(214, 2, 16, 32),
    )
    assert room_loads([]) == ()
