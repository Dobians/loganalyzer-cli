import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'src'))

from loganalyzer import LogAnalyzer, LogPipeline, make_level_filter, make_endpoint_filter
from loganalyzer.logger import setup_logger


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description='Анализатор логов веб-сервера')
    parser.add_argument('-i', '--input', required=True, help='Путь к файлу логов')
    parser.add_argument('-o', '--output', help='Путь для сохранения результата (JSON)')
    parser.add_argument('--mode', choices=['process', 'analyze', 'stats'], default='stats')
    parser.add_argument('--level', help='Фильтр по уровню (INFO, WARNING, ERROR, DEBUG)')
    parser.add_argument('--endpoint', help='Фильтр по префиксу эндпоинта')
    parser.add_argument('-v', '--verbose', action='store_true', help='Подробное логирование')
    return parser


def main():
    args = build_parser().parse_args()
    logger = setup_logger(verbose=args.verbose)
    logger.info(f'Чтение логов из {args.input}')
    analyzer = LogAnalyzer.from_file(args.input)

    pipeline = LogPipeline()
    if args.level:
        pipeline.add_filter(make_level_filter(args.level))
    if args.endpoint:
        pipeline.add_filter(make_endpoint_filter(args.endpoint))

    filtered = pipeline.run(analyzer.entries)

    if args.mode == 'process':
        result = [e.__dict__ for e in filtered]
    elif args.mode == 'analyze':
        result = {'count': len(filtered), 'errors': sum(1 for e in filtered if e.status >= 400)}
    else:
        result = LogAnalyzer(filtered).get_stats()

    output_text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).write_text(output_text, encoding='utf-8')
        logger.info(f'Результат сохранён в {args.output}')
    else:
        print(output_text)


if __name__ == '__main__':
    main()
