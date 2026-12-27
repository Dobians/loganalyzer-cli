"""Пакет loganalyzer для анализа логов веб-сервера."""

from .analyzers.log_analyzer import LogAnalyzer, LogEntry
from .factories.filter_factories import (
    make_endpoint_filter,
    make_level_filter,
    make_status_filter,
)
from .factories.filters import (
    create_level_filter,
    create_path_filter,
    create_pipeline,
    create_status_filter,
)
from .pipeline.log_pipeline import LogPipeline

__version__ = "1.0.0"

__all__ = [
    "__version__",
    "create_level_filter",
    "create_path_filter",
    "create_status_filter",
    "create_pipeline",
    "LogAnalyzer",
    "LogEntry",
    "LogPipeline",
    "make_level_filter",
    "make_endpoint_filter",
    "make_status_filter",
]
