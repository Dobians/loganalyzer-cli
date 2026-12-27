"""Компоненты анализа журналов модуля log_pipeline."""


class LogPipeline:
    """Цепочка предикатов."""

    def __init__(self):
        self._steps = []

    def add_filter(self, predicate):
        """Добавляет условие отбора."""
        self._steps.append(predicate)
        return self

    def run(self, entries):
        """Отбирает записи по всем условиям."""
        result = list(entries)
        for predicate in self._steps:
            result = [e for e in result if predicate(e)]
        return result
