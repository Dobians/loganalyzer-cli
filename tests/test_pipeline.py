"""Тесты модуля test_pipeline."""

from loganalyzer import (
    LogAnalyzer,
    LogPipeline,
    make_endpoint_filter,
    make_level_filter,
)
from loganalyzer.pipeline.processor import LogPipeline as RecordPipeline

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


def test_processor_copy():
    """Без шагов возвращает отдельный список с исходными записями."""
    rows = [{"status": 200}]
    pipeline = RecordPipeline()
    result = pipeline.process(rows)
    assert len(pipeline) == 0
    assert result == rows and result is not rows


def test_processor_order():
    """Шаг из конструктора выполняется до добавленного шага."""
    rows = [{"status": 200}, {"status": 500}, {"status": 404}]
    pipeline = RecordPipeline([lambda data: data[1:]])
    assert pipeline.add_step(lambda data: data[:1]) is pipeline
    assert len(pipeline) == 2
    assert pipeline.process(rows) == [{"status": 500}]


def test_processor_empty():
    """Шаг получает пустой список, если входных данных нет."""
    pipeline = RecordPipeline().add_step(lambda data: [{"size": len(data)}])
    assert pipeline.process([]) == [{"size": 0}]
