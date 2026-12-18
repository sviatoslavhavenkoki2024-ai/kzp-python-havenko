"""Предметна модель: заняття, підтипи, протокол і незмінні підсумки."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

MIN_PERIOD = 1
MAX_PERIOD = 8


@runtime_checkable
class RoomNeeding(Protocol):
    """Контракт для аналізу завантаження: аудиторія й потреба в місцях."""

    @property
    def room(self) -> int:
        """Номер аудиторії."""
        ...

    def room_need(self) -> int:
        """Кількість місць, потрібних для заняття."""
        ...


class Lesson:
    """Базове заняття з перевіркою полів через властивості.

    Підтипи визначають :meth:`room_need` і :attr:`kind`.
    """

    kind = "заняття"

    def __init__(self, subject: str, teacher: str, day: str, period: int, room: int) -> None:
        # Присвоєння через властивості запускає ту саму перевірку, що й setter.
        self.subject = subject
        self.teacher = teacher
        self.day = day
        self.period = period
        self.room = room

    @staticmethod
    def _text(value: str, name: str) -> str:
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"поле {name} має бути непорожнім рядком")
        return value.strip()

    @property
    def subject(self) -> str:
        """Назва предмета (непорожня)."""
        return self._subject

    @subject.setter
    def subject(self, value: str) -> None:
        self._subject = self._text(value, "subject")

    @property
    def teacher(self) -> str:
        """Викладач (непорожній)."""
        return self._teacher

    @teacher.setter
    def teacher(self, value: str) -> None:
        self._teacher = self._text(value, "teacher")

    @property
    def day(self) -> str:
        """День тижня (непорожній)."""
        return self._day

    @day.setter
    def day(self, value: str) -> None:
        self._day = self._text(value, "day")

    @property
    def period(self) -> int:
        """Номер пари 1..8."""
        return self._period

    @period.setter
    def period(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError("поле period має бути цілим числом")
        if not MIN_PERIOD <= value <= MAX_PERIOD:
            raise ValueError(f"поле period має бути в межах {MIN_PERIOD}..{MAX_PERIOD}: {value}")
        self._period = value

    @property
    def room(self) -> int:
        """Номер аудиторії (> 0)."""
        return self._room

    @room.setter
    def room(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError("поле room має бути цілим числом")
        if value <= 0:
            raise ValueError(f"поле room має бути більшим за 0: {value}")
        self._room = value

    @property
    def sort_key(self) -> tuple[int, str]:
        """Ключ впорядкування: номер пари, потім предмет."""
        return self._period, self._subject

    def room_need(self) -> int:
        """Потреба в місцях; визначається підтипом."""
        raise NotImplementedError

    def __str__(self) -> str:
        return f"пара {self.period} – {self.subject} ({self.teacher}, {self.day}, ауд. {self.room})"

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}(subject={self.subject!r}, teacher={self.teacher!r}, "
            f"day={self.day!r}, period={self.period!r}, room={self.room!r})"
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Lesson):
            return NotImplemented
        return type(self) is type(other) and (
            self.subject,
            self.teacher,
            self.day,
            self.period,
            self.room,
        ) == (other.subject, other.teacher, other.day, other.period, other.room)

    # Об'єкт змінний (є setter-и), тому не хешується.
    __hash__ = None  # type: ignore[assignment]


class Lecture(Lesson):
    """Лекція для потоку: потрібна велика аудиторія."""

    kind = "лекція"
    STREAM_SEATS = 60

    def room_need(self) -> int:
        """Місця для лекційного потоку."""
        return self.STREAM_SEATS


class Practice(Lesson):
    """Практичне заняття для підгрупи: місце для кожного студента й викладача."""

    kind = "практика"
    SUBGROUP_SIZE = 15

    def room_need(self) -> int:
        """Місця для підгрупи плюс місце викладача."""
        return self.SUBGROUP_SIZE + 1


@dataclass(frozen=True)
class RoomLoad:
    """Завантаження однієї аудиторії."""

    room: int
    lessons: int
    max_need: int
    total_need: int


@dataclass(frozen=True)
class ReportSummary:
    """Незмінний підсумок завантаження аудиторій."""

    count: int
    loads: tuple[RoomLoad, ...]

    @property
    def total_need(self) -> int:
        """Сумарна потреба в місцях за тиждень."""
        return sum(load.total_need for load in self.loads)

    @property
    def busiest(self) -> RoomLoad | None:
        """Найзавантаженіша аудиторія (більше занять, за рівності – менший номер)."""
        return min(self.loads, key=lambda load: (-load.lessons, load.room), default=None)
