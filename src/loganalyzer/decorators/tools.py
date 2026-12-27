"""Декораторы для логирования, подсчёта вызовов и кэширования."""

import functools
import logging
from collections.abc import Callable
from typing import Any

logger = logging.getLogger("loganalyzer.decorators")


def log_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Логирует вызов функции и её завершение на уровне DEBUG."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        """Проверяет сценарий er."""
        logger.debug(
            "Вызов %s (args=%s, kwargs=%s)", func.__name__, len(args), kwargs
        )
        result = func(*args, **kwargs)
        logger.debug("Завершён %s", func.__name__)
        return result

    return wrapper


def count_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Подсчитывает количество вызовов функции в атрибуте calls."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        """Проверяет сценарий er."""
        wrapper.calls += 1  # type: ignore[attr-defined]
        return func(*args, **kwargs)

    wrapper.calls = 0  # type: ignore[attr-defined]
    return wrapper


def cache_result(func: Callable[..., Any]) -> Callable[..., Any]:
    """Кэширует результаты вызовов функции по позиционным аргументам."""
    cache: dict[tuple[Any, ...], Any] = {}

    @functools.wraps(func)
    def wrapper(*args: Any) -> Any:
        """Проверяет сценарий er."""
        if args in cache:
            logger.debug("Попадание в кэш для %s", func.__name__)
            return cache[args]
        result = func(*args)
        cache[args] = result
        return result

    wrapper.cache_clear = cache.clear  # type: ignore[attr-defined]
    return wrapper
