"""Centralized settings loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True, slots=True)
class Settings:
    """Immutable runtime configuration for the automation framework."""

    base_url: str
    environment: str
    request_timeout: int
    max_retries: int
    retry_backoff_factor: float
    verify_ssl: bool
    auth_username: str
    auth_password: str
    response_time_threshold: float
    log_level: str
    log_to_file: bool
    log_to_console: bool
    allure_results_dir: Path
    html_report_dir: Path
    logs_dir: Path
    schemas_dir: Path
    testdata_dir: Path


def _as_bool(value: str | None, default: bool = True) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings(
        base_url=os.getenv("BASE_URL", "https://dummyjson.com").rstrip("/"),
        environment=os.getenv("ENVIRONMENT", "qa"),
        request_timeout=int(os.getenv("REQUEST_TIMEOUT", "30")),
        max_retries=int(os.getenv("MAX_RETRIES", "3")),
        retry_backoff_factor=float(os.getenv("RETRY_BACKOFF_FACTOR", "0.5")),
        verify_ssl=_as_bool(os.getenv("VERIFY_SSL"), True),
        auth_username=os.getenv("AUTH_USERNAME", "emilys"),
        auth_password=os.getenv("AUTH_PASSWORD", "emilyspass"),
        response_time_threshold=float(os.getenv("RESPONSE_TIME_THRESHOLD", "2.0")),
        log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
        log_to_file=_as_bool(os.getenv("LOG_TO_FILE"), True),
        log_to_console=_as_bool(os.getenv("LOG_TO_CONSOLE"), True),
        allure_results_dir=PROJECT_ROOT
        / os.getenv("ALLURE_RESULTS_DIR", "reports/allure-results"),
        html_report_dir=PROJECT_ROOT
        / os.getenv("HTML_REPORT_DIR", "reports/html"),
        logs_dir=PROJECT_ROOT / "logs",
        schemas_dir=PROJECT_ROOT / "schemas",
        testdata_dir=PROJECT_ROOT / "testdata",
    )


settings: Settings = get_settings()
