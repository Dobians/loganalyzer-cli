# loganalyzer-cli

Жук Максим Евгеньевич, ИТ-4, ПГНИУ. Проверяющий — Лабутин И.А.

[Репозиторий](https://github.com/Dobians/loganalyzer-cli) · [Отчёт](REPORT.md)

Тема №5. Утилита помогает найти медленные маршруты и отличить ошибки HTTP от сообщений уровня ERROR. Режим `process` выдаёт массив записей, `analyze` считает совпадения и ответы с кодом от 400, `stats` строит распределения по уровням и статусам, показывает пять самых частых путей и среднее время ответа.

## Установка

Откройте корень проекта в активном окружении Python 3.10+ с Git. Проверено на Python 3.12.3. Для самой утилиты достаточно стандартной библиотеки. Для тестов установите зависимости.

```sh
python -m pip install -r requirements.txt
```

## Структура

- `main.py` разбирает аргументы и записывает результат.
- `src/loganalyzer/` содержит анализатор, фильтры, конвейер, декораторы и настройку журнала.
- `data/server.log` содержит пример входа, `examples/demo_usage.sh` показывает запуск в Bash.
- `tests/` содержит тесты, `benchmark.py` измеряет функции и режимы через timeit.

## Формат входного файла .log

Текст UTF-8 в файле `.log` или `.txt`. На каждой непустой строке идут дата и время в квадратных скобках, уровень в скобках, путь без пробелов, числовой статус HTTP и целое число миллисекунд с суффиксом `ms`. Неверная структура строки прерывает обработку. Парсер не проверяет календарную корректность даты.

```text
[2026-12-07 14:32:01] [INFO] /api/users 200 120ms
[2026-12-07 14:32:05] [INFO] /api/products 200 95ms
[2026-12-07 14:32:10] [ERROR] /api/users 500 234ms
[2026-12-07 14:32:15] [WARNING] /api/orders 404 45ms
```

## Аргументы CLI

| Аргумент | Короткий | Тип | Назначение |
| --- | --- | --- | --- |
| --input | -i | Path | Обязательный путь к журналу |
| --output | -o | Path | Записать JSON в файл. По умолчанию вывод в stdout |
| --mode | -m | str | process, analyze или stats (по умолчанию) |
| --level | — | str | Уровень без учёта регистра |
| --status | — | int | Точный код ответа |
| --path | — | str | Подстрока пути без учёта регистра |
| --endpoint | — | str | Префикс пути с учётом регистра |
| --verbose | -v | флаг | Показать DEBUG |
| --help | -h | флаг | Показать справку |

Условия применяются совместно. События идут в stderr и дописываются в `data/app.log`. Базовый уровень INFO, с `-v` включается DEBUG. Пустая выборка даёт WARNING. Код 0 означает успех, 1 — ошибку чтения, 2 — неверные аргументы или данные, 3 — ошибку записи результата или открытия журнала событий.

## Примеры запуска

```sh
python main.py --help
python main.py -i data/server.log -o data/output.json --mode process --level ERROR
python main.py -i data/server.log --mode analyze --status 500
python main.py -i data/server.log --mode stats --path "/api/users" -v
python main.py -i data/server.log -m stats
```

В примере есть три события ERROR и пять ответов HTTP с кодами от 400. Два из них имеют уровень WARNING.

## Тесты, покрытие, профилирование и история

```sh
python -m pytest tests/ -v
coverage run -m pytest tests/
coverage report -m
python -m cProfile -s cumulative main.py -i data/server.log --mode stats
python benchmark.py
git log --graph --oneline --all
```

Coverage учитывает `main.py` и весь `src`. Для сравнения режимов benchmark.py запускает отдельные процессы из корня проекта.

## Презентация

[Слайды для защиты (PDF)](Defense.pdf) · [Редактируемая версия (PowerPoint)](Defense.pptx)
