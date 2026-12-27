# Итоговый проект: loganalyzer-cli

> Разработка профессиональной консольной утилиты
> Курс «Программирование на Python»

## 1. Титульная часть

| Поле | Значение |
| --- | --- |
| Название проекта | loganalyzer-cli |
| Предметная область | №5. Обработчик логов веб-сервера |
| Автор | Жук Максим Евгеньевич |
| Группа | ИТ-4, ПГНИУ |
| Проверяющий | Лабутин И.А. |
| Репозиторий | https://github.com/Dobians/loganalyzer-cli |
| Дата подготовки к сдаче | 27.12.2026 |
| Версия | 1.0.0 |

## 2. Описание предметной области

### 2.1. Что делает проект

Тема №5. Утилита помогает найти медленные маршруты и отличить ошибки HTTP от сообщений уровня ERROR. Режим `process` выдаёт массив записей, `analyze` считает совпадения и ответы с кодом от 400, `stats` строит распределения по уровням и статусам, показывает пять самых частых путей и среднее время ответа.

На примере сервера видно, почему одного уровня ERROR недостаточно. Ответы 401 и 404 отмечены как WARNING. Для оценки доступности маршрута важны и эти ответы.

### 2.2. Какие данные обрабатываются

Текст UTF-8 в файле `.log` или `.txt`. На каждой непустой строке идут дата и время в квадратных скобках, уровень в скобках, путь без пробелов, числовой статус HTTP и целое число миллисекунд с суффиксом `ms`. Неверная структура строки прерывает обработку. Парсер не проверяет календарную корректность даты.

Построчный формат позволяет читать обычные серверные журналы без предварительной конвертации. Каждый запрос становится объектом LogEntry. Для фильтрации и экспорта используются словари с полями timestamp, level, endpoint, status и duration_ms.

### 2.3. Пример входных данных

```text
[2026-12-07 14:32:01] [INFO] /api/users 200 120ms
[2026-12-07 14:32:05] [INFO] /api/products 200 95ms
[2026-12-07 14:32:10] [ERROR] /api/users 500 234ms
[2026-12-07 14:32:15] [WARNING] /api/orders 404 45ms
```

## 3. Архитектура проекта

### 3.1. Структура каталогов

```text
loganalyzer-cli/
├── main.py, benchmark.py, requirements.txt, LICENSE
├── README.md, REPORT.md, .gitignore, .coveragerc, pytest.ini
├── data/server.log
├── examples/demo_usage.sh
├── src/loganalyzer/
│   ├── __init__.py, logger.py
│   ├── analyzers/   (__init__.py, log_analyzer.py)
│   ├── factories/   (__init__.py, filters.py, filter_factories.py)
│   ├── decorators/  (__init__.py, timing.py, tools.py)
│   └── pipeline/    (__init__.py, log_pipeline.py, processor.py)
└── tests/ (__init__.py, test_analyzers.py, test_factories.py,
           test_pipeline.py, test_cli.py)
```

### 3.2. Описание модулей

| Модуль | Назначение | Связь с ЛР |
| --- | --- | --- |
| analyzers | Разбор строк и статистика | 7, 9 |
| factories | Условия отбора и композиция | 8 |
| pipeline | Цепочка предикатов для объектов или шагов для словарей | 8 |
| decorators | Регистрация вызовов, счётчик и таймер | 8 |
| main.py | Аргументы и ввод-вывод | 10 |
| logger.py | Настройка двух обработчиков | 11 |
| tests | Проверки пакета и CLI | 12 |

### 3.3. Реализованные компоненты

LogAnalyzer.from_file читает UTF-8 и передаёт текст в from_string. Конструктор from_string собирает записи через LogEntry.from_line и возвращает `cls(entries)`. Метод `__len__` считает записи, `__str__` даёт краткое описание, `__iter__` обеспечивает перебор, `__call__` запускает режим.

Фабрики create_level_filter, create_status_filter и create_path_filter запоминают условие в замыкании. create_pipeline последовательно применяет фильтры к списку словарей. Для префикса --endpoint сохранён объектный LogPipeline с make_endpoint_filter. Метод errors_between выбирает ошибки по включительным границам времени формата ГГГГ-ММ-ДД ЧЧ:ММ:СС.

Декораторы @log_calls и @count_calls регистрируют вызовы анализатора и считают их. @measure_time измеряет get_stats через perf_counter. Обёртки сохраняют метаданные через functools.wraps. Итог сериализуется в JSON.

### 3.4. Аргументы CLI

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

## 4. Результаты тестирования

### 4.1. Сводка тестов

| Показатель | Значение |
| --- | --- |
| Всего тестов | 25 |
| Пройдено | 25 |
| Провалено | 0 |
| Покрытие | 92% |

Учтены main.py и все модули src, включая неиспользуемый в CLI вариант pipeline/processor.py. Тестовые файлы в процент не входят.

### 4.2. Вывод запуска тестов

В выводе pytest абсолютные пути заменены обозначениями <repo> и <venv>.

```text
python -m pytest tests/ -v
============================= test session starts =============================
platform win32 -- Python 3.12.3, pytest-9.2.0, pluggy-1.7.0 -- <venv>\Scripts\python.exe
cachedir: .pytest_cache
rootdir: <repo>
configfile: pytest.ini
collecting ... collected 25 items

tests/test_analyzers.py::test_from_string_len PASSED                     [  4%]
tests/test_analyzers.py::test_get_stats PASSED                           [  8%]
tests/test_analyzers.py::test_invalid_line_raises PASSED                 [ 12%]
tests/test_analyzers.py::test_iter_and_repr PASSED                       [ 16%]
tests/test_analyzers.py::test_from_file_sample PASSED                    [ 20%]
tests/test_cli.py::test_process PASSED                                   [ 24%]
tests/test_cli.py::test_analyze PASSED                                   [ 28%]
tests/test_cli.py::test_empty PASSED                                     [ 32%]
tests/test_cli.py::test_logging PASSED                                   [ 36%]
tests/test_cli.py::test_missing PASSED                                   [ 40%]
tests/test_cli.py::test_bad_input PASSED                                 [ 44%]
tests/test_cli.py::test_mode PASSED                                      [ 48%]
tests/test_cli.py::test_write PASSED                                     [ 52%]
tests/test_cli.py::test_period PASSED                                    [ 56%]
tests/test_factories.py::test_level_filter_match PASSED                  [ 60%]
tests/test_factories.py::test_level_filter_no_match PASSED               [ 64%]
tests/test_factories.py::test_endpoint_filter_match PASSED               [ 68%]
tests/test_factories.py::test_endpoint_filter_no_match PASSED            [ 72%]
tests/test_factories.py::test_status_filter_range PASSED                 [ 76%]
tests/test_pipeline.py::test_pipeline_empty PASSED                       [ 80%]
tests/test_pipeline.py::test_pipeline_single_filter PASSED               [ 84%]
tests/test_pipeline.py::test_pipeline_chained_filters PASSED             [ 88%]
tests/test_pipeline.py::test_processor_copy PASSED                       [ 92%]
tests/test_pipeline.py::test_processor_order PASSED                      [ 96%]
tests/test_pipeline.py::test_processor_empty PASSED                      [100%]

============================= 25 passed in 0.09s ==============================
```

### 4.3. Отчёт о покрытии кода

```text
python -m coverage run -m pytest tests/
============================= test session starts =============================
platform win32 -- Python 3.12.3, pytest-9.2.0, pluggy-1.7.0
rootdir: <repo>
configfile: pytest.ini
collected 25 items

tests\test_analyzers.py .....                                            [ 20%]
tests\test_cli.py .........                                              [ 56%]
tests\test_factories.py .....                                            [ 76%]
tests\test_pipeline.py ......                                            [100%]

============================= 25 passed in 0.17s ==============================
python -m coverage report -m
Name                                            Stmts   Miss  Cover   Missing
-----------------------------------------------------------------------------
main.py                                            59      5    92%   51-53, 83, 95
src\loganalyzer\__init__.py                         6      0   100%
src\loganalyzer\analyzers\__init__.py               2      0   100%
src\loganalyzer\analyzers\log_analyzer.py          74      1    99%   93
src\loganalyzer\decorators\__init__.py              2      0   100%
src\loganalyzer\decorators\timing.py               19      5    74%   28-34
src\loganalyzer\decorators\tools.py                32     11    66%   42-55
src\loganalyzer\factories\__init__.py               3      0   100%
src\loganalyzer\factories\filter_factories.py      13      0   100%
src\loganalyzer\factories\filters.py               33      0   100%
src\loganalyzer\logger.py                          16      0   100%
src\loganalyzer\pipeline\__init__.py                2      0   100%
src\loganalyzer\pipeline\log_pipeline.py           11      0   100%
src\loganalyzer\pipeline\processor.py              20      0   100%
-----------------------------------------------------------------------------
TOTAL                                             292     22    92%
```

### 4.4. Что покрывают тесты

| Группа | Тестов | Что проверяется |
| --- | --- | --- |
| Анализатор | 5 | Оба конструктора, разбор, статистика, исключение и итерация |
| Фабрики | 5 | Уровень, префикс, границы статусов |
| Конвейер | 6 | Фильтры объектов, копирование списка словарей, порядок шагов и пустой ввод |
| CLI и период | 9 | Коды 0–3, пустой ввод без деления на ноль, отсутствующий файл, ошибка парсинга, запись, логирование, период |

## 5. Результаты профилирования

### 5.1. Профилирование через `cProfile`

Первые пять строк по накопленному времени. Вложенные вызовы входят во время вызывающей функции.

```text
python -m cProfile -s cumulative main.py -i data/server.log --mode stats
         27179 function calls (26454 primitive calls) in 0.078 seconds

   Ordered by: cumulative time

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
     38/1    0.001    0.000    0.078    0.078 {built-in method builtins.exec}
        1    0.000    0.000    0.078    0.078 main.py:1(<module>)
     44/7    0.000    0.000    0.074    0.011 <frozen importlib._bootstrap>:1349(_find_and_load)
     44/7    0.000    0.000    0.074    0.011 <frozen importlib._bootstrap>:1304(_find_and_load_unlocked)
        8    0.000    0.000    0.070    0.009 __init__.py:1(<module>)
```

### 5.2. Профилирование через `timeit`

Файл data/server.log содержит 10 строк. Время чтения исключено. Приведён минимум из пяти серий по 1000 вызовов. Для get_stats записи уже разобраны.

| Функция | 1000 вызовов (с) | Один вызов (мс) |
| --- | --- | --- |
| from_string | 0.019092 | 0.019092 |
| get_stats | 0.009081 | 0.009081 |

```text
python benchmark.py
from_string: 19.092 us/call
get_stats: 9.081 us/call
process: 152.527 ms/run
analyze: 149.835 ms/run
stats: 156.771 ms/run
```

### 5.3. Сравнение режимов работы

Минимум из пяти запусков отдельного процесса на том же файле без фильтров. Время включает старт Python, импорт, чтение, журнал и формирование JSON. stdout и stderr направлены в DEVNULL.

| Режим | Время (с) |
| --- | --- |
| process | 0.152527 |
| analyze | 0.149835 |
| stats | 0.156771 |

### 5.4. Узкое место и рекомендация по оптимизации

На коротком журнале загрузка модулей _find_and_load заняла 0,074 с из 0,078 с профилируемого выполнения. Для серии файлов стоит добавить пакетный режим с одним запуском интерпретатора. Разница между режимами на таком входе не позволяет судить об их скорости на больших файлах.

Внутри пакета разбор строк занял примерно вдвое больше времени, чем агрегация готовых записей. Для повторных запросов можно переиспользовать объект анализатора. В этой версии get_stats уже собирает частоты и сумму за один проход. Отдельный замер ускорения относительно старой версии не проводился.

## 6. Выводы

### 6.1. Что удалось

На десяти запросах обнаружены пять ответов с кодом от 400. Фильтр по статусу 500 оставляет два запроса. Для /api/users получены три записи, одна ошибка и среднее время 168 мс.

### 6.2. Что не удалось / возникшие трудности

В исходном проекте фильтры словарей ожидали поле path, а разборщик создавал endpoint. Фильтр теперь учитывает оба имени. Весь файл по-прежнему загружается в память. На больших журналах потребление памяти не измерялось.

### 6.3. Что можно улучшить в будущем

Добавить построчную агрегацию, проверку календарной даты и тесты отдельного конвейера для словарей.

## Приложение А. Примеры запуска

```text
python main.py --help
python main.py -i data/server.log -o data/output.json --mode process --level ERROR
python main.py -i data/server.log --mode analyze --status 500
python main.py -i data/server.log --mode stats --path "/api/users" -v
python main.py -i data/server.log -m stats
```

## Приложение Б. Пример содержимого `data/app.log`

```text
2026-12-27 20:25:14,187 [INFO] loganalyzer: Чтение логов из data\server.log
2026-12-27 20:25:14,342 [INFO] loganalyzer: Чтение логов из data\server.log
2026-12-27 20:25:37,620 [INFO] loganalyzer: Чтение логов из data\server.log
2026-12-27 20:25:37,782 [INFO] loganalyzer: Чтение логов из data\server.log
2026-12-27 20:25:37,782 [DEBUG] loganalyzer.decorators: Вызов __call__ (args=3, kwargs={})
2026-12-27 20:25:37,782 [DEBUG] loganalyzer.factories: [path_filter:/api/users] осталось: 3
2026-12-27 20:25:37,784 [DEBUG] loganalyzer.decorators: get_stats выполнена за 1.569 ms
2026-12-27 20:25:37,784 [DEBUG] loganalyzer.decorators: Завершён __call__
```

## Приложение В. История коммитов

Снимок на момент замеров до сохранения отчёта. Верхний коммит создан локально в ветке feature/course-review.

```text
git log --graph --oneline --all
* 5f54ab5 Complete log filters, CLI errors, logging, coverage tests and benchmarks
* 976ddbe Update README.md
* bfa2417 Update README.md
* 1aab986 Update README.md
* d38a357 docs: add README and REPORT with test and profiling results
* 048b349 chore: make demo_usage.sh executable
* 7dddeac test: add unit tests for factories, analyzers and pipeline
* d8f2a9d feat: implement analyzer, decorators, filter factories and pipeline
* aba3799 feat: add package structure and logger setup
* 2949b42 chore: add repo config, license and sample server log
* 69feecd test: add unit tests for factories, analyzer and pipeline
* 563d656 feat: add CLI entry point and demo script
* 6c88a08 feat: implement LogAnalyzer with classmethods and dunder methods
* 8958b2c feat: implement filter factories and LogPipeline
* 978ef6b feat: add logging module and function decorators
```
