"""Сравнение функций и полного запуска CLI на одном журнале."""

import subprocess
import sys
from pathlib import Path
from timeit import repeat

from main import LogAnalyzer


def benchmark():
    """Печатает минимум из пяти серий в расчёте на один вызов."""
    path = Path("data/server.log")
    text = path.read_text(encoding="utf-8")
    a = LogAnalyzer.from_string(text)
    for name, fn in [
        ("from_string", lambda: LogAnalyzer.from_string(text)),
        ("get_stats", a.get_stats),
    ]:
        seconds = min(repeat(fn, repeat=5, number=1000))
        print(f"{name}: {seconds * 1000:.3f} us/call")

    def run(mode):
        subprocess.run(
            [sys.executable, "main.py", "-i", str(path), "-m", mode],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    for mode in ("process", "analyze", "stats"):
        elapsed = min(repeat(lambda m=mode: run(m), repeat=5, number=1))
        print(f"{mode}: {elapsed * 1000:.3f} ms/run")


if __name__ == "__main__":
    benchmark()
