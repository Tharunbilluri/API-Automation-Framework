"""
Authentication tests — valid / invalid / missing field scenarios.
"""

from __future__ import annotations

from typing import Any

import allure
import pytest

from api.auth_api import AuthApi
from api.base_api import BaseApiClient
from utils.assertions import ApiAssertions


@allure.epic("Authentication")
@allure.feature("Login")
@pytest.mark.auth
@pytest.mark.regression
class TestAuthentication:
    @allure.story("Valid credentials return token")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    def test_valid_login(
        self,
        auth_api: AuthApi,
        login_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        creds = login_data["valid"]
        response = auth_api.login(creds["username"], creds["password"])
        assert_api.assert_status_code(response, 200)
        assert_api.assert_response_time(response)
        body = response.json()
        assert_api.assert_key_exists(body, "accessToken")
        assert_api.assert_key_exists(body, "username")
        assert body["username"] == creds["username"]

    @allure.story("Invalid password is rejected")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.negative
    def test_invalid_login(
        self,
        auth_api: AuthApi,
        login_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        creds = login_data["invalid_password"]
        response = auth_api.login(
            creds["username"],
            creds["password"],
            store_token=False,
        )
        assert_api.assert_status_code(response, (400, 401))
        body = response.json()
        assert_api.assert_key_exists(body, "message")

    @allure.story("Missing password is rejected")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_missing_password(
        self,
        auth_api: AuthApi,
        login_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        payload = login_data["missing_password"]
        response = auth_api.post("/auth/login", json=payload, authenticated=False)
        assert_api.assert_status_code(response, (400, 401))

    @allure.story("Missing username is rejected")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_missing_username(
        self,
        auth_api: AuthApi,
        login_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        payload = login_data["missing_username"]
        response = auth_api.post("/auth/login", json=payload, authenticated=False)
        assert_api.assert_status_code(response, (400, 401))

    @allure.story("Invalid / missing token on protected flow")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.negative
    def test_invalid_token(self, assert_api: ApiAssertions) -> None:
        client = BaseApiClient()
        client.set_token("invalid.jwt.token.here")
        # DummyJSON /auth/me requires a valid token
        response = client.get("/auth/me", authenticated=True)
        assert_api.assert_status_code(response, (401, 403))
        client.close()

    @allure.story("Unauthorized request without token")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.negative
    def test_unauthorized_request(self, assert_api: ApiAssertions) -> None:
        client = BaseApiClient()
        client.clear_token()
        response = client.get("/auth/me", authenticated=False)
        assert_api.assert_status_code(response, (401, 403))
        client.close()

    @allure.story("Missing Content-Type still handled")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.negative
    def test_missing_headers(
        self,
        auth_api: AuthApi,
        login_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        creds = login_data["valid"]
        response = auth_api.post(
            "/auth/login",
            json=creds,
            headers={"Content-Type": ""},
            authenticated=False,
        )
        # API may accept or reject; we assert it does not 5xx
        assert response.status_code < 500, f"Server error: {response.status_code}"
