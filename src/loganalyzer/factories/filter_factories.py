"""Компоненты анализа журналов модуля filter_factories."""


def make_level_filter(level: str):
    """Сравнивает уровни без учёта регистра."""
    target = level.upper()

    def _filter(entry):
        return entry.level.upper() == target

    return _filter


def make_endpoint_filter(prefix: str):
    """Проверяет префикс пути."""

    def _filter(entry):
        return entry.endpoint.startswith(prefix)

    return _filter


def make_status_filter(min_status: int, max_status: int = 599):
    """Проверяет диапазон кодов HTTP."""

    def _filter(entry):
        return min_status <= entry.status <= max_status

    return _filter
