"""Shared assertion helpers for HTTP responses."""

from __future__ import annotations

from typing import Any, Iterable, Mapping, Optional

import allure
from requests import Response

from config.settings import settings
from utils.schema_validator import schema_validator


class ApiAssertions:
    """Reusable assertions with clear failure messages and Allure steps."""

    @staticmethod
    @allure.step("Assert status code == {expected}")
    def assert_status_code(response: Response, expected: int | Iterable[int]) -> None:
        expected_set = {expected} if isinstance(expected, int) else set(expected)
        actual = response.status_code
        assert actual in expected_set, (
            f"Unexpected status code. Expected one of {sorted(expected_set)}, "
            f"got {actual}. Body: {ApiAssertions._safe_body(response)}"
        )

    @staticmethod
    @allure.step("Assert response time < {threshold}s")
    def assert_response_time(
        response: Response,
        threshold: Optional[float] = None,
    ) -> None:
        limit = threshold if threshold is not None else settings.response_time_threshold
        elapsed = response.elapsed.total_seconds()
        assert elapsed < limit, (
            f"Response time {elapsed:.3f}s exceeded threshold {limit}s "
            f"for {response.request.method} {response.url}"
        )

    @staticmethod
    @allure.step("Assert JSON key '{key}' exists")
    def assert_key_exists(body: Mapping[str, Any], key: str) -> None:
        assert key in body, (
            f"Expected key '{key}' in response body. Keys: {list(body.keys())}"
        )

    @staticmethod
    @allure.step("Assert JSON path equals expected")
    def assert_json_value(body: Mapping[str, Any], key: str, expected: Any) -> None:
        ApiAssertions.assert_key_exists(body, key)
        actual = body[key]
        assert actual == expected, (
            f"Value mismatch for '{key}': expected={expected!r}, actual={actual!r}"
        )

    @staticmethod
    @allure.step("Assert response body is non-empty")
    def assert_non_empty(body: Any) -> None:
        assert body is not None, "Response body is None"
        if isinstance(body, (list, dict, str)):
            assert len(body) > 0, "Response body is empty"

    @staticmethod
    @allure.step("Assert schema: {schema_filename}")
    def assert_schema(body: Any, schema_filename: str) -> None:
        schema_validator.validate(body, schema_filename)

    @staticmethod
    def _safe_body(response: Response) -> str:
        try:
            return str(response.json())[:500]
        except ValueError:
            return (response.text or "")[:500]


assertions = ApiAssertions()
