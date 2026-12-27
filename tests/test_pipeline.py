"""Тесты модуля test_pipeline."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from loganalyzer import (
    LogAnalyzer,
    LogPipeline,
    make_endpoint_filter,
    make_level_filter,
)

TEXT = (
    "[2026-12-07 14:32:01] [INFO] /api/users 200 100ms\n"
    "[2026-12-07 14:32:10] [ERROR] /api/users 500 300ms\n"
    "[2026-12-07 14:32:15] [ERROR] /api/orders 500 200ms\n"
)


def test_pipeline_empty():
    """Проверяет сценарий pipeline empty."""
    a = LogAnalyzer.from_string(TEXT)
    assert len(LogPipeline().run(a.entries)) == 3


def test_pipeline_single_filter():
    """Проверяет сценарий pipeline single filter."""
    a = LogAnalyzer.from_string(TEXT)
    res = LogPipeline().add_filter(make_level_filter("ERROR")).run(a.entries)
    assert len(res) == 2


def test_pipeline_chained_filters():
    """Проверяет сценарий pipeline chained filters."""
    a = LogAnalyzer.from_string(TEXT)
    res = (
        LogPipeline()
        .add_filter(make_level_filter("ERROR"))
        .add_filter(make_endpoint_filter("/api/orders"))
        .run(a.entries)
    )
    assert len(res) == 1
    assert res[0].endpoint == "/api/orders"
