"""Фабрики-замыкания для фильтрации записей веб-сервера."""

import logging
from collections.abc import Callable
from typing import Any

logger = logging.getLogger("loganalyzer.factories")

LogRecord = dict[str, Any]
FilterFunc = Callable[[list[LogRecord]], list[LogRecord]]


def create_level_filter(level: str) -> FilterFunc:
    """Создаёт фильтр записей по уровню логирования."""
    target = level.upper()

    def _filter(records: list[LogRecord]) -> list[LogRecord]:
        result = [r for r in records if r.get("level", "").upper() == target]
        logger.debug("[level_filter:%s] осталось: %d", target, len(result))
        return result

    return _filter


def create_status_filter(status_code: int) -> FilterFunc:
    """Создаёт фильтр записей по HTTP статус-коду."""

    def _filter(records: list[LogRecord]) -> list[LogRecord]:
        result = [r for r in records if r.get("status") == status_code]
        logger.debug(
            "[status_filter:%d] осталось: %d", status_code, len(result)
        )
        return result

    return _filter


def create_path_filter(path_pattern: str) -> FilterFunc:
    """Создаёт фильтр записей по вхождению подстроки в путь запроса."""
    pattern = path_pattern.lower()

    def _filter(records: list[LogRecord]) -> list[LogRecord]:
        result = [
            r
            for r in records
            if pattern in r.get("path", r.get("endpoint", "")).lower()
        ]
        logger.debug("[path_filter:%s] осталось: %d", pattern, len(result))
        return result

    return _filter


def create_pipeline(filters: list[FilterFunc]) -> FilterFunc:
    """Объединяет список фильтров в одну последовательную функцию."""

    def _apply(records: list[LogRecord]) -> list[LogRecord]:
        current = list(records)
        for flt in filters:
            current = flt(current)
        return current

    return _apply
