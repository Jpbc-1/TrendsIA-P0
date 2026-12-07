"""Configuração centralizada de logs de execução sem exposição de segredos."""

import logging
from pathlib import Path

DEFAULT_LOG_PATH = Path("logs") / "app.log"
LOGGER_NAME = "resumosmart"


def configure_logging(
    log_path: Path | str = DEFAULT_LOG_PATH,
    level: int = logging.INFO,
) -> logging.Logger:
    """Configura o logger da aplicação gravando eventos estruturados em arquivo."""
    target = Path(log_path)
    target.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(level)
    logger.propagate = False

    for handler in list(logger.handlers):
        handler.close()
        logger.removeHandler(handler)

    file_handler = logging.FileHandler(target, encoding="utf-8")
    file_handler.setLevel(level)
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger


def get_logger() -> logging.Logger:
    """Retorna o logger principal da aplicação."""
    return logging.getLogger(LOGGER_NAME)
