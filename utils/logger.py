"""Structured logging for API automation (console + timestamped file)."""

from __future__ import annotations

import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

from config.settings import settings

_LOGGERS: dict[str, logging.Logger] = {}
_FILE_HANDLERS: list[logging.Handler] | None = None


def _ensure_logs_dir() -> Path:
    settings.logs_dir.mkdir(parents=True, exist_ok=True)
    return settings.logs_dir


def _get_file_handlers() -> list[logging.Handler]:
    """Create shared file handlers once for the whole process."""
    global _FILE_HANDLERS
    if _FILE_HANDLERS is not None:
        return _FILE_HANDLERS

    if not settings.log_to_file:
        _FILE_HANDLERS = []
        return _FILE_HANDLERS

    logs_dir = _ensure_logs_dir()
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handlers: list[logging.Handler] = []
    for path in (logs_dir / f"api_automation_{stamp}.log", logs_dir / "latest.log"):
        handler = logging.FileHandler(path, encoding="utf-8")
        handler.setLevel(logging.DEBUG)
        handler.setFormatter(formatter)
        handlers.append(handler)

    _FILE_HANDLERS = handlers
    return _FILE_HANDLERS


def get_logger(name: str = "api_automation") -> logging.Logger:
    """Return a configured logger (idempotent per name)."""
    if name in _LOGGERS:
        return _LOGGERS[name]

    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, settings.log_level, logging.INFO))
    logger.propagate = False

    if not logger.handlers:
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        if settings.log_to_console:
            console = logging.StreamHandler(sys.stdout)
            console.setLevel(logging.DEBUG)
            console.setFormatter(formatter)
            logger.addHandler(console)
        for handler in _get_file_handlers():
            logger.addHandler(handler)

    _LOGGERS[name] = logger
    return logger


def log_request(
    method: str,
    url: str,
    headers: Optional[dict] = None,
    body: Optional[object] = None,
    logger: Optional[logging.Logger] = None,
) -> None:
    log = logger or get_logger("http.request")
    safe_headers = _redact_headers(headers or {})
    log.info(">>> REQUEST  %s %s", method.upper(), url)
    log.debug(">>> Headers: %s", safe_headers)
    if body is not None:
        log.debug(">>> Body: %s", body)


def log_response(
    status_code: int,
    url: str,
    elapsed: float,
    body: Optional[object] = None,
    logger: Optional[logging.Logger] = None,
) -> None:
    log = logger or get_logger("http.response")
    log.info("<<< RESPONSE %s %s (%.3fs)", status_code, url, elapsed)
    if body is not None:
        log.debug("<<< Body: %s", body)


def _redact_headers(headers: dict) -> dict:
    redacted: dict = {}
    sensitive = {"authorization", "cookie", "set-cookie", "x-api-key"}
    for key, value in headers.items():
        if key.lower() in sensitive:
            redacted[key] = "***REDACTED***"
        else:
            redacted[key] = value
    return redacted
