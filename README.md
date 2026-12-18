# Розклад занять (варіант 3) – Python, лабораторна робота № 6

Пакет `kzp_lab06` читає CSV-розклад, перевіряє й перетворює поля, виконує
обчислення варіанта 3 та записує детермінований текстовий звіт.

## Формат CSV

UTF-8, роздільник – кома, заголовок обов'язковий: `subject,teacher,day,period,room`.
Поле з комою береться в лапки: `"Алгоритми, структури даних",Гнатюк Р. В.,П'ятниця,8,305`.

| Поле | Тип | Правило |
|---|---|---|
| subject, teacher, day | str | не порожні, пробіли по краях прибираються |
| period | int | номер пари 1..8 |
| room | int | > 0 |

Порожній файл або файл лише із заголовком – коректний порожній вхід (звіт із нулями).

## Обчислення

- відбір – заняття заданого дня (`--day`, типово `Понеділок`);
- словник – кількість занять за викладачем;
- множина – аудиторії;
- звіт – перша й остання пара (дня й тижня), дублікати ключа (subject, day, period).

## Модулі

`errors.py` (DataError) → `loader.py` (csv.DictReader) → `analysis.py` → `reporting.py` → `cli.py`.

## Запуск

```text
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS, Ubuntu
python -m pip install -e ".[dev]"

python -m kzp_lab06.cli data/input.csv reports/summary.txt
kzp-report data/input.csv reports/summary.txt --day Четвер
python -m pytest
ruff check .
ruff format --check .
python -m build
```

Коди завершення: 0 – успіх, 2 – помилка даних (`DataError`) або аргументів.
