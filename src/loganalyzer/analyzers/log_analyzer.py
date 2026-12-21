import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from ..decorators.timing import measure_time

LOG_PATTERN = re.compile(
    r'^\[(?P<timestamp>[^\]]+)\]\s+\[(?P<level>\w+)\]\s+(?P<endpoint>\S+)\s+(?P<status>\d+)\s+(?P<duration>\d+)ms$'
)


@dataclass(frozen=True)
class LogEntry:
    timestamp: str
    level: str
    endpoint: str
    status: int
    duration_ms: int

    @classmethod
    def from_line(cls, line: str):
        match = LOG_PATTERN.match(line.strip())
        if not match:
            raise ValueError(f'Неверный формат строки лога: {line!r}')
        d = match.groupdict()
        return cls(
            timestamp=d['timestamp'],
            level=d['level'],
            endpoint=d['endpoint'],
            status=int(d['status']),
            duration_ms=int(d['duration']),
        )


class LogAnalyzer:
    def __init__(self, entries=None):
        self.entries = list(entries) if entries else []

    @classmethod
    def from_string(cls, text: str):
        entries = []
        for line in text.splitlines():
            line = line.strip()
            if line:
                entries.append(LogEntry.from_line(line))
        return cls(entries)

    @classmethod
    def from_file(cls, path: str):
        return cls.from_string(Path(path).read_text(encoding='utf-8'))

    @measure_time
    def get_stats(self) -> dict:
        levels = Counter(e.level for e in self.entries)
        endpoints = Counter(e.endpoint for e in self.entries)
        avg_ms = (
            sum(e.duration_ms for e in self.entries) / len(self.entries)
            if self.entries else 0.0
        )
        return {
            'total': len(self.entries),
            'levels': dict(levels),
            'top_endpoints': endpoints.most_common(5),
            'avg_duration_ms': round(avg_ms, 2),
        }

    def __len__(self):
        return len(self.entries)

    def __iter__(self):
        return iter(self.entries)

    def __repr__(self):
        return f'LogAnalyzer(entries={len(self.entries)})'
