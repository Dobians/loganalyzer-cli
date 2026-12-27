"""Компоненты анализа журналов модуля logger."""

import logging
from pathlib import Path


def setup_logging(
    name: str = "loganalyzer",
    log_file: str = "data/app.log",
    verbose: bool = False,
) -> logging.Logger:
    """Настраивает stderr и дозапись событий в файл."""
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG if verbose else logging.INFO)
    if not logger.handlers:
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)
        fmt = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
        )
        fh = logging.FileHandler(log_file, mode="a", encoding="utf-8")
        fh.setFormatter(fmt)
        logger.addHandler(fh)
        ch = logging.StreamHandler()
        ch.setFormatter(fmt)
        logger.addHandler(ch)
    return logger


setup_logger = setup_logging
