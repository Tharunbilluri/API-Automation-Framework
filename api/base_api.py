"""Base HTTP client: session, auth, retry, logging, and Allure attachments."""

from __future__ import annotations

from typing import Any, Mapping, MutableMapping, Optional
from urllib.parse import urljoin

import allure
import requests
from requests import Response, Session
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from config.settings import Settings, settings
from utils.logger import get_logger, log_request, log_response

logger = get_logger(__name__)


class ApiError(Exception):
    """Raised when an HTTP call fails at the transport layer."""

    def __init__(self, message: str, response: Optional[Response] = None) -> None:
        super().__init__(message)
        self.response = response


class BaseApiClient:
    """HTTP client wrapping `requests.Session` with retries and Bearer auth."""

    def __init__(
        self,
        base_url: Optional[str] = None,
        config: Optional[Settings] = None,
        session: Optional[Session] = None,
    ) -> None:
        self.config = config or settings
        self.base_url = (base_url or self.config.base_url).rstrip("/") + "/"
        self.session: Session = session or requests.Session()
        self._token: Optional[str] = None
        self._default_headers: MutableMapping[str, str] = {
            "Accept": "application/json",
            "Content-Type": "application/json",
        }
        self._configure_retries()

    def _configure_retries(self) -> None:
        retry = Retry(
            total=self.config.max_retries,
            connect=self.config.max_retries,
            read=self.config.max_retries,
            status=self.config.max_retries,
            backoff_factor=self.config.retry_backoff_factor,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=frozenset(
                {"GET", "PUT", "DELETE", "HEAD", "OPTIONS", "TRACE", "POST", "PATCH"}
            ),
            raise_on_status=False,
        )
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    def set_token(self, token: Optional[str]) -> None:
        self._token = token
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"
        else:
            self.session.headers.pop("Authorization", None)

    def clear_token(self) -> None:
        self.set_token(None)

    def _build_url(self, endpoint: str) -> str:
        return urljoin(self.base_url, endpoint.lstrip("/"))

    def _merge_headers(
        self,
        headers: Optional[Mapping[str, str]],
        *,
        authenticated: bool = True,
    ) -> dict[str, str]:
        merged = dict(self._default_headers)
        if authenticated and self._token:
            merged["Authorization"] = f"Bearer {self._token}"
        if headers:
            merged.update(headers)
        if not authenticated:
            merged.pop("Authorization", None)
        return merged

    def request(
        self,
        method: str,
        endpoint: str,
        *,
        params: Optional[Mapping[str, Any]] = None,
        json: Optional[Any] = None,
        data: Optional[Any] = None,
        headers: Optional[Mapping[str, str]] = None,
        authenticated: bool = True,
        timeout: Optional[float] = None,
        **kwargs: Any,
    ) -> Response:
        url = self._build_url(endpoint)
        final_headers = self._merge_headers(headers, authenticated=authenticated)
        timeout = timeout if timeout is not None else self.config.request_timeout

        log_request(method, url, final_headers, json if json is not None else data, logger)

        with allure.step(f"{method.upper()} {endpoint}"):
            try:
                response = self.session.request(
                    method=method.upper(),
                    url=url,
                    params=params,
                    json=json,
                    data=data,
                    headers=final_headers,
                    timeout=timeout,
                    verify=self.config.verify_ssl,
                    **kwargs,
                )
            except requests.RequestException as exc:
                logger.exception("HTTP request failed: %s %s — %s", method, url, exc)
                raise ApiError(f"Request failed: {method} {url} — {exc}") from exc

            try:
                body_preview: Any = response.json()
            except ValueError:
                body_preview = response.text

            log_response(
                response.status_code,
                url,
                response.elapsed.total_seconds(),
                body_preview,
                logger,
            )
            self._attach_allure(method, url, final_headers, json, response, body_preview)
            return response

    @staticmethod
    def _attach_allure(
        method: str,
        url: str,
        headers: Mapping[str, str],
        request_body: Any,
        response: Response,
        response_body: Any,
    ) -> None:
        safe_headers = {
            k: ("***REDACTED***" if k.lower() == "authorization" else v)
            for k, v in headers.items()
        }
        allure.attach(
            f"{method.upper()} {url}\nHeaders: {safe_headers}\nBody: {request_body}",
            name="Request",
            attachment_type=allure.attachment_type.TEXT,
        )
        allure.attach(
            f"Status: {response.status_code}\n"
            f"Time: {response.elapsed.total_seconds():.3f}s\n"
            f"Body: {response_body}",
            name="Response",
            attachment_type=allure.attachment_type.TEXT,
        )

    def get(
        self,
        endpoint: str,
        *,
        params: Optional[Mapping[str, Any]] = None,
        headers: Optional[Mapping[str, str]] = None,
        authenticated: bool = True,
        **kwargs: Any,
    ) -> Response:
        return self.request(
            "GET",
            endpoint,
            params=params,
            headers=headers,
            authenticated=authenticated,
            **kwargs,
        )

    def post(
        self,
        endpoint: str,
        *,
        json: Optional[Any] = None,
        data: Optional[Any] = None,
        headers: Optional[Mapping[str, str]] = None,
        authenticated: bool = True,
        **kwargs: Any,
    ) -> Response:
        return self.request(
            "POST",
            endpoint,
            json=json,
            data=data,
            headers=headers,
            authenticated=authenticated,
            **kwargs,
        )

    def put(
        self,
        endpoint: str,
        *,
        json: Optional[Any] = None,
        headers: Optional[Mapping[str, str]] = None,
        authenticated: bool = True,
        **kwargs: Any,
    ) -> Response:
        return self.request(
            "PUT",
            endpoint,
            json=json,
            headers=headers,
            authenticated=authenticated,
            **kwargs,
        )

    def patch(
        self,
        endpoint: str,
        *,
        json: Optional[Any] = None,
        headers: Optional[Mapping[str, str]] = None,
        authenticated: bool = True,
        **kwargs: Any,
    ) -> Response:
        return self.request(
            "PATCH",
            endpoint,
            json=json,
            headers=headers,
            authenticated=authenticated,
            **kwargs,
        )

    def delete(
        self,
        endpoint: str,
        *,
        headers: Optional[Mapping[str, str]] = None,
        authenticated: bool = True,
        **kwargs: Any,
    ) -> Response:
        return self.request(
            "DELETE",
            endpoint,
            headers=headers,
            authenticated=authenticated,
            **kwargs,
        )

    def close(self) -> None:
        self.session.close()
