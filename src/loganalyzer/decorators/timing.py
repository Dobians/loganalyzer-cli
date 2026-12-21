import functools
import time
from ..logger import setup_logger

_logger = setup_logger('loganalyzer.decorators')


def measure_time(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = (time.perf_counter() - start) * 1000
        _logger.debug(f'{func.__name__} выполнена за {elapsed:.3f} ms')
        return result
    return wrapper


def log_calls(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        _logger.info(f'Вызов {func.__name__}')
        return func(*args, **kwargs)
    return wrapper
