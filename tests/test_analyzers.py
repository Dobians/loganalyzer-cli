"""Тесты модуля test_analyzers."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from loganalyzer import LogAnalyzer, LogEntry

TEXT = (
    "[2026-12-07 14:32:01] [INFO] /api/users 200 100ms\n"
    "[2026-12-07 14:32:10] [ERROR] /api/users 500 300ms\n"
)


def test_from_string_len():
    """Проверяет сценарий from string len."""
    analyzer = LogAnalyzer.from_string(TEXT)
    assert len(analyzer) == 2


def test_get_stats():
    """Проверяет сценарий get stats."""
    stats = LogAnalyzer.from_string(TEXT).get_stats()
    assert stats["total"] == 2
    assert stats["levels"]["ERROR"] == 1
    assert stats["avg_duration_ms"] == 200.0


def test_invalid_line_raises():
    """Проверяет сценарий invalid line raises."""
    with pytest.raises(ValueError):
        LogEntry.from_line("bad line")


def test_iter_and_repr():
    """Проверяет сценарий iter and repr."""
    analyzer = LogAnalyzer.from_string(TEXT)
    assert list(analyzer)[0].endpoint == "/api/users"
    assert "LogAnalyzer(entries=2)" == repr(analyzer)


def test_from_file_sample():
    """Проверяет сценарий from file sample."""
    sample_path = Path(__file__).parent.parent / "data" / "server.log"
    analyzer = LogAnalyzer.from_file(str(sample_path))
    assert len(analyzer) >= 5
