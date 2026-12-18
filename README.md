# Розклад занять (варіант 3) – Python, лабораторні роботи № 6–7

Пакет `kzp_lab06` (ЛР № 6) читає CSV-розклад у словники, `kzp_lab07` (ЛР № 7) –
у об'єкти `Lecture`/`Practice`. Обидва записують детермінований текстовий звіт;
звіт ЛР № 7 = звіт ЛР № 6 + розділ «Завантаження аудиторій».

## Формат CSV

UTF-8, роздільник – кома, заголовок обов'язковий: `subject,teacher,day,period,room[,kind]`.
Стовпець `kind` (`лекція` / `практика`) потрібен лише ЛР № 7; без нього заняття – лекція.
Поле з комою береться в лапки: `"Алгоритми, структури даних",Гнатюк Р. В.,П'ятниця,8,305`.

| Поле | Тип | Правило |
|---|---|---|
| subject, teacher, day | str | не порожні, пробіли по краях прибираються |
| period | int | номер пари 1..8 |
| room | int | > 0 |
| kind | str | `лекція` або `практика` (ЛР № 7, необов'язковий) |

Порожній файл або файл лише із заголовком – коректний порожній вхід (звіт із нулями).

## Обчислення

- відбір – заняття заданого дня (`--day`, типово `Понеділок`);
- словник – кількість занять за викладачем;
- множина – аудиторії;
- звіт – перша й остання пара (дня й тижня), дублікати ключа (subject, day, period).

## Модулі

`errors.py` (DataError) → `loader.py` (csv.DictReader) → `analysis.py` → `reporting.py` → `cli.py`.
У `kzp_lab07` додано `models.py`: `Lesson` (властивості з перевіркою), `Lecture`
(`room_need()` = 60), `Practice` (`room_need()` = 16), протокол `RoomNeeding`,
`@dataclass(frozen=True)` `RoomLoad` і `ReportSummary`; `ReportWriter` – контекстний
менеджер безпечного запису звіту.

## Запуск

```text
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS, Ubuntu
python -m pip install -e ".[dev]"

python -m kzp_lab06.cli data/input.csv reports/summary.txt
kzp-report data/input.csv reports/summary.txt --day Четвер
kzp-oop-report data/input.csv reports/oop-summary.txt
python -m pytest
ruff check .
ruff format --check .
python -m build
```

Коди завершення: 0 – успіх, 2 – помилка даних (`DataError`) або аргументів.
