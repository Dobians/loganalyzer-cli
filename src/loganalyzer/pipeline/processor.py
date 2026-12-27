"""Класс-конвейер для последовательной обработки записей лога."""

import logging
from collections.abc import Callable
from typing import Any

logger = logging.getLogger("loganalyzer.pipeline")

StepFunc = Callable[[list[dict[str, Any]]], list[dict[str, Any]]]


class LogPipeline:
    """Последовательно применяет шаги фильтрации к записям."""

    def __init__(self, steps: list[StepFunc] | None = None) -> None:
        self._steps: list[StepFunc] = list(steps) if steps else []

    def add_step(self, step: StepFunc) -> "LogPipeline":
        """Добавляет шаг в конвейер и возвращает self."""
        self._steps.append(step)
        return self

    def process(self, records: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Прогоняет список записей через все шаги конвейера."""
        current = list(records)
        logger.debug(
            "Запуск конвейера: %d шагов, %d записей",
            len(self._steps),
            len(current),
        )
        for idx, step in enumerate(self._steps, start=1):
            current = step(current)
            logger.debug(
                "После шага %d осталось записей: %d", idx, len(current)
            )
        return current

    def __len__(self) -> int:
        return len(self._steps)
