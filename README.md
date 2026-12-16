# Вариант 2. «Переговорная на двоих»

REST-сервис на FastAPI: бронирует переговорные на один день, отклоняет пересечения и освобождает интервалы после отмены.

## Установка

Нужен Python 3.12.

```bash
git clone https://github.com/daria0021/A-meeting-room-for-two.git
cd A-meeting-room-for-two
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
```

## Запуск

```bash
python -m uvicorn app:app
```

Сервис доступен на http://127.0.0.1:8000, документация на http://127.0.0.1:8000/docs.

Начальные данные берутся из `examples/config.json`. Другой файл можно указать в переменной `APP_CONFIG`.

## Тесты и линтер

```bash
python -m pytest -q
ruff check .
```

## Демонстрационный сценарий

Выполняется по порядку на только что запущенном сервере (команды для bash; в Windows используйте Git Bash).

| № | Действие | Ожидаемый ответ |
|---|----------|-----------------|
| 1 | Начальное состояние | `200 {"active_ids":[]}` |
| 2 | A, 10–12, `b1` | `201 {"id":"b1"}` |
| 3 | A, 11–12, `b2` | `409 {"detail":"overlap"}` |
| 4 | A, 12–13, `b2` | `201 {"id":"b2"}` |
| 5 | B, 10–12, `b3` | `201 {"id":"b3"}` |
| 6 | Отмена `b1` | `204`, пустое тело |
| 7 | A, 10–12, `b4` | `201 {"id":"b4"}` |
| 8 | Итоговое состояние | `200 {"active_ids":["b2","b3","b4"]}` |

```bash
# 1
curl -i http://127.0.0.1:8000/state
# 2
curl -i -X POST http://127.0.0.1:8000/bookings -H "Content-Type: application/json" -d '{"id":"b1","room":"A","start":10,"end":12}'
# 3
curl -i -X POST http://127.0.0.1:8000/bookings -H "Content-Type: application/json" -d '{"id":"b2","room":"A","start":11,"end":12}'
# 4
curl -i -X POST http://127.0.0.1:8000/bookings -H "Content-Type: application/json" -d '{"id":"b2","room":"A","start":12,"end":13}'
# 5
curl -i -X POST http://127.0.0.1:8000/bookings -H "Content-Type: application/json" -d '{"id":"b3","room":"B","start":10,"end":12}'
# 6
curl -i -X DELETE http://127.0.0.1:8000/bookings/b1
# 7
curl -i -X POST http://127.0.0.1:8000/bookings -H "Content-Type: application/json" -d '{"id":"b4","room":"A","start":10,"end":12}'
# 8
curl -i http://127.0.0.1:8000/state
```

## GitHub Actions: один PR

- [Запуск с ошибкой](https://github.com/daria0021/A-meeting-room-for-two/actions/runs/49787270799/job/153385451507?pr=1)
- [Успешный запуск после исправления](https://github.com/daria0021/A-meeting-room-for-two/actions/runs/49788430890/job/153389466541?pr=1)
