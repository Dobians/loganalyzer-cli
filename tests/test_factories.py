"""Тесты модуля test_factories."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from loganalyzer import (
    LogEntry,
    make_endpoint_filter,
    make_level_filter,
    make_status_filter,
)

SAMPLE = LogEntry("2026-12-07 14:32:10", "ERROR", "/api/users", 500, 234)


def test_level_filter_match():
    """Проверяет сценарий level filter match."""
    assert make_level_filter("error")(SAMPLE) is True


def test_level_filter_no_match():
    """Проверяет сценарий level filter no match."""
    assert make_level_filter("INFO")(SAMPLE) is False


def test_endpoint_filter_match():
    """Проверяет сценарий endpoint filter match."""
    assert make_endpoint_filter("/api/")(SAMPLE) is True


def test_endpoint_filter_no_match():
    """Проверяет сценарий endpoint filter no match."""
    assert make_endpoint_filter("/admin/")(SAMPLE) is False


def test_status_filter_range():
    """Проверяет сценарий status filter range."""
    assert make_status_filter(500, 599)(SAMPLE) is True
    assert make_status_filter(200, 299)(SAMPLE) is False
