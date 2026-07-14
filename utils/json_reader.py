"""JSON file reader for data-driven tests."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from config.settings import settings
from utils.logger import get_logger

logger = get_logger(__name__)


class JsonReader:
    """Load JSON fixtures from testdata/."""

    def __init__(self, base_dir: Path | None = None) -> None:
        self.base_dir = base_dir or settings.testdata_dir

    def load(self, filename: str) -> Any:
        path = self.base_dir / filename
        if not path.exists():
            raise FileNotFoundError(f"Test data file not found: {path}")

        with path.open(encoding="utf-8") as handle:
            data = json.load(handle)

        logger.debug("Loaded test data from %s", path)
        return data


json_reader = JsonReader()
