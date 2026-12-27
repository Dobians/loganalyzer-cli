"""Проверки параметров CLI и обработки ошибок."""

import json
import logging
from pathlib import Path

import pytest

from loganalyzer import LogAnalyzer
from main import main

SAMPLE = Path("data/server.log").resolve()


@pytest.fixture(autouse=True)
def workspace(tmp_path, monkeypatch):
    """Изолирует журнал каждого запуска."""
    monkeypatch.chdir(tmp_path)
    logger = logging.getLogger("loganalyzer")
    yield
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        handler.close()


def test_process():
    """Проверяет совместное действие трёх фильтров и запись JSON."""
    args = "-m process --level error --status 500 --path users -o out.json"
    assert main(["-i", str(SAMPLE), *args.split()]) == 0
    rows = json.loads(Path("out.json").read_text())
    assert len(rows) == 1 and rows[0]["duration_ms"] == 234


def test_analyze(capsys):
    """Проверяет подсчёт ошибок на выбранном маршруте."""
    assert (
        main(["-i", str(SAMPLE), "-m", "analyze", "--endpoint", "/api/users"])
        == 0
    )
    assert json.loads(capsys.readouterr().out) == {"count": 3, "errors": 1}


def test_empty(capsys):
    """Проверяет пустой журнал и защиту от деления на ноль."""
    Path("empty").touch()
    assert main(["-i", "empty"]) == 0
    out = capsys.readouterr()
    assert "WARNING" in out.err
    assert json.loads(out.out)["avg_duration_ms"] == 0


def test_logging(capsys):
    """Проверяет дозапись и переключение подробности."""
    args = ["-i", str(SAMPLE)]
    assert main(args) == 0
    log = Path("data/app.log")
    before = log.read_bytes()
    assert before and b"DEBUG" not in before
    assert main(args + ["-v"]) == 0
    assert log.read_bytes().startswith(before)
    assert b"DEBUG" in log.read_bytes()
    assert "DEBUG" in capsys.readouterr().err


def test_missing(capsys):
    """Отсутствующий вход возвращает 1."""
    assert main(["-i", "absent"]) == 1
    assert "ERROR" in capsys.readouterr().err


def test_bad_input():
    """Ошибка формата возвращает 2."""
    Path("bad").write_text("bad")
    assert main(["-i", "bad"]) == 2


def test_mode():
    """argparse отклоняет неизвестный режим."""
    with pytest.raises(SystemExit) as exc:
        main(["-i", "file", "-m", "typo"])
    assert exc.value.code == 2


def test_write():
    """Путь к каталогу вместо файла возвращает 3."""
    assert main(["-i", str(SAMPLE), "-o", "."]) == 3


def test_period():
    """Включает обе границы периода и исключает успешные запросы."""
    a = LogAnalyzer.from_file(SAMPLE)
    assert str(a) == "Записей: 10"
    errors = a.errors_between("2026-12-07 14:32:10", "2026-12-07 14:32:25")
    assert [r.status for r in errors] == [500, 404, 500]
    stats = a("stats")
    assert stats["statuses"][500] == 2
    assert stats["errors"] == 5
    assert stats["top_endpoints"][0] == ("/api/users", 3)
