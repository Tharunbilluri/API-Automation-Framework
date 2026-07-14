"""Authentication API client for DummyJSON /auth."""

from __future__ import annotations

from typing import Any, Optional

import allure
from requests import Response

from api.base_api import BaseApiClient
from utils.logger import get_logger

logger = get_logger(__name__)


class AuthApi(BaseApiClient):
    """Client for DummyJSON authentication endpoints."""

    LOGIN_PATH = "/auth/login"

    @allure.step("Login as '{username}'")
    def login(
        self,
        username: str,
        password: str,
        *,
        expires_in_mins: int = 30,
        store_token: bool = True,
    ) -> Response:
        """Authenticate and optionally store the access token on this client."""
        payload: dict[str, Any] = {
            "username": username,
            "password": password,
            "expiresInMins": expires_in_mins,
        }
        response = self.post(self.LOGIN_PATH, json=payload, authenticated=False)

        if store_token and response.ok:
            token = self.extract_token(response)
            if token:
                self.set_token(token)
                logger.info("Login successful for user '%s'", username)
            else:
                logger.warning("Login OK but no token found in response body")
        elif not response.ok:
            logger.warning(
                "Login failed for '%s' — status %s",
                username,
                response.status_code,
            )

        return response

    @staticmethod
    def extract_token(response: Response) -> Optional[str]:
        """Extract Bearer token from DummyJSON login response."""
        try:
            body = response.json()
        except ValueError:
            return None
        return body.get("accessToken") or body.get("token")
