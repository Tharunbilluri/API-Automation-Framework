"""JSON Schema validation helpers."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft7Validator, ValidationError, validate

from config.settings import settings
from utils.logger import get_logger

logger = get_logger(__name__)


class SchemaValidator:
    """Validate API response bodies against Draft-7 JSON Schemas."""

    def __init__(self, schemas_dir: Path | None = None) -> None:
        self.schemas_dir = schemas_dir or settings.schemas_dir
        self._cache: dict[str, dict[str, Any]] = {}

    def load_schema(self, schema_filename: str) -> dict[str, Any]:
        if schema_filename in self._cache:
            return self._cache[schema_filename]

        path = self.schemas_dir / schema_filename
        if not path.exists():
            raise FileNotFoundError(f"Schema not found: {path}")

        with path.open(encoding="utf-8") as handle:
            schema = json.load(handle)

        self._cache[schema_filename] = schema
        return schema

    def validate(
        self,
        response_body: Any,
        schema_filename: str,
        *,
        raise_on_error: bool = True,
    ) -> bool:
        """Validate response_body against a schema file. Returns True if valid."""
        schema = self.load_schema(schema_filename)
        try:
            validate(instance=response_body, schema=schema, cls=Draft7Validator)
            logger.debug("Schema validation passed: %s", schema_filename)
            return True
        except ValidationError as exc:
            logger.error(
                "Schema validation FAILED for %s: %s (path=%s)",
                schema_filename,
                exc.message,
                list(exc.absolute_path),
            )
            if raise_on_error:
                raise
            return False


schema_validator = SchemaValidator()
