"""Компоненты анализа журналов модуля timing."""

import functools
import logging
import time

_logger = logging.getLogger("loganalyzer.decorators")


def measure_time(func):
    """Измеряет время выполнения в миллисекундах."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        """Проверяет сценарий er."""
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = (time.perf_counter() - start) * 1000
        _logger.debug(f"{func.__name__} выполнена за {elapsed:.3f} ms")
        return result

    return wrapper


def log_calls(func):
    """Записывает имя вызываемой функции."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        """Проверяет сценарий er."""
        _logger.info(f"Вызов {func.__name__}")
        return func(*args, **kwargs)

    return wrapper
