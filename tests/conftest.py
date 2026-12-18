"""Спільні фікстури тестів."""

from pathlib import Path

import pytest

HEADER = "subject,teacher,day,period,room\n"


@pytest.fixture
def write_csv(tmp_path: Path):
    """Записує CSV-текст у тимчасовий файл і повертає шлях."""

    def _write(text: str, name: str = "input.csv") -> Path:
        path = tmp_path / name
        path.write_text(text, encoding="utf-8", newline="")
        return path

    return _write
