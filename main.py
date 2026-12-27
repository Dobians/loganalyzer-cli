"""Командный интерфейс анализатора журналов."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from loganalyzer import (
    LogAnalyzer,
    LogPipeline,
    create_level_filter,
    create_path_filter,
    create_pipeline,
    create_status_filter,
    make_endpoint_filter,
)
from loganalyzer.logger import setup_logging


def build_parser():
    """Опиши режимы анализа, пути и условия отбора."""
    p = argparse.ArgumentParser(description="Анализатор логов веб-сервера")
    p.add_argument(
        "-i", "--input", required=True, type=Path, help="Журнал UTF-8"
    )
    p.add_argument("-o", "--output", type=Path, help="Файл JSON")
    p.add_argument(
        "-m",
        "--mode",
        choices=["process", "analyze", "stats"],
        default="stats",
        help="По умолчанию stats",
    )
    p.add_argument("--level", help="Уровень события")
    p.add_argument("--status", type=int, help="Код HTTP")
    p.add_argument("--path", help="Подстрока пути")
    p.add_argument("--endpoint", help="Префикс пути")
    p.add_argument(
        "-v", "--verbose", action="store_true", help="Включить DEBUG"
    )
    return p


def main(argv=None):
    """Выполни запрос и верни код завершения для оболочки."""
    args = build_parser().parse_args(argv)
    try:
        logger = setup_logging(verbose=args.verbose)
    except OSError as exc:
        sys.stderr.write(f"Не удалось открыть журнал: {exc}\n")
        return 3
    try:
        logger.info("Чтение логов из %s", args.input)
        analyzer = LogAnalyzer.from_file(args.input)
    except OSError as exc:
        logger.error("Ошибка чтения: %s", exc)
        return 1
    except ValueError as exc:
        logger.error("Ошибка данных: %s", exc)
        return 2
    filters = []
    if args.level:
        filters.append(create_level_filter(args.level))
    if args.status is not None:
        filters.append(create_status_filter(args.status))
    if args.path:
        filters.append(create_path_filter(args.path))
    if args.endpoint:
        pipeline = LogPipeline().add_filter(
            make_endpoint_filter(args.endpoint)
        )
        analyzer = LogAnalyzer(pipeline.run(analyzer))
    result = analyzer(args.mode, create_pipeline(filters) if filters else None)
    output_text = json.dumps(result, ensure_ascii=False, indent=2)
    try:
        if args.output:
            if args.output.resolve() in (
                args.input.resolve(),
                Path("data/app.log").resolve(),
            ):
                raise OSError("Выберите отдельный файл результата")
            args.output.write_text(output_text, encoding="utf-8")
            logger.info("Результат сохранён в %s", args.output)
        else:
            print(output_text)
    except OSError as exc:
        logger.error("Ошибка записи: %s", exc)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
