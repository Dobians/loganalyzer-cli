"""Компоненты анализа журналов модуля log_analyzer."""

import logging
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from ..decorators.timing import measure_time
from ..decorators.tools import count_calls, log_calls

LOG_PATTERN = re.compile(
    r"^\[(?P<timestamp>[^\]]+)\]\s+\[(?P<level>\w+)\]\s+"
    r"(?P<endpoint>\S+)\s+(?P<status>\d+)\s+(?P<duration>\d+)ms$"
)


@dataclass(frozen=True)
class LogEntry:
    """Запись веб-сервера."""

    timestamp: str
    level: str
    endpoint: str
    status: int
    duration_ms: int

    @classmethod
    def from_line(cls, line: str):
        """Разбирает строку журнала."""
        match = LOG_PATTERN.match(line.strip())
        if not match:
            raise ValueError(f"Неверный формат строки лога: {line!r}")
        d = match.groupdict()
        return cls(
            timestamp=d["timestamp"],
            level=d["level"],
            endpoint=d["endpoint"],
            status=int(d["status"]),
            duration_ms=int(d["duration"]),
        )


class LogAnalyzer:
    """Коллекция запросов и методы анализа."""

    def __init__(self, entries=None):
        self.entries = list(entries) if entries else []

    @classmethod
    def from_string(cls, text: str):
        """Разбирает непустые строки текста."""
        entries = []
        for line in text.splitlines():
            line = line.strip()
            if line:
                entries.append(LogEntry.from_line(line))
        return cls(entries)

    @classmethod
    def from_file(cls, path: str):
        """Читает журнал в UTF-8."""
        return cls.from_string(Path(path).read_text(encoding="utf-8"))

    def __str__(self):
        return f"Записей: {len(self)}"

    def errors_between(self, start, end):
        """Возвращает ошибки HTTP в интервале ISO с обеими границами."""
        return [
            e for e in self if e.status >= 400 and start <= e.timestamp <= end
        ]

    @log_calls
    @count_calls
    def __call__(self, mode="stats", pipeline=None):
        """Возвращает записи, число ошибок или статистику выборки."""
        if mode == "stats" and pipeline is None and self:
            return self.get_stats()
        rows = [vars(e).copy() for e in self]
        if pipeline:
            rows = pipeline(rows)
        if not rows:
            logging.getLogger(__name__).warning("Нет подходящих записей")
        if mode == "process":
            return rows
        if mode == "analyze":
            return {
                "count": len(rows),
                "errors": sum(r["status"] >= 400 for r in rows),
            }
        if mode != "stats":
            raise ValueError(mode)
        return type(self)(LogEntry(**r) for r in rows).get_stats()

    @measure_time
    def get_stats(self) -> dict:
        """Считает частоты и среднее время ответа за один проход."""
        levels, statuses, endpoints = Counter(), Counter(), Counter()
        total_ms = 0
        for entry in self:
            levels[entry.level] += 1
            endpoints[entry.endpoint] += 1
            statuses[entry.status] += 1
            total_ms += entry.duration_ms
        avg_ms = total_ms / len(self.entries) if self.entries else 0.0
        return {
            "total": len(self.entries),
            "levels": dict(levels),
            "statuses": dict(statuses),
            "errors": sum(n for s, n in statuses.items() if s >= 400),
            "top_endpoints": endpoints.most_common(5),
            "avg_duration_ms": round(avg_ms, 2),
        }

    def __len__(self):
        return len(self.entries)

    def __iter__(self):
        return iter(self.entries)

    def __repr__(self):
        return f"LogAnalyzer(entries={len(self.entries)})"
