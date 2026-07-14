"""
Smoke suite — critical-path checks for fast CI feedback.
"""

from __future__ import annotations

from typing import Any

import allure
import pytest

from api.auth_api import AuthApi
from api.orders_api import OrdersApi
from api.products_api import ProductsApi
from api.users_api import UsersApi
from utils.assertions import ApiAssertions


@allure.epic("Smoke")
@allure.feature("Critical Path")
@pytest.mark.smoke
class TestSmokeSuite:
    """Minimal happy-path coverage across major resources."""

    @allure.story("Auth login works")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_smoke_valid_login(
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
        assert_api.assert_non_empty(body["accessToken"])

    @allure.story("Users list is reachable")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_smoke_get_users(
        self,
        users_api: UsersApi,
        users_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        response = users_api.get_all(limit=5)
        assert_api.assert_status_code(response, 200)
        assert_api.assert_response_time(response)
        body = response.json()
        for key in users_data["users_list_keys"]:
            assert_api.assert_key_exists(body, key)
        assert len(body["users"]) > 0

    @allure.story("Products list is reachable")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_smoke_get_products(
        self,
        products_api: ProductsApi,
        products_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        response = products_api.get_all(limit=5)
        assert_api.assert_status_code(response, 200)
        assert_api.assert_response_time(response)
        body = response.json()
        for key in products_data["products_list_keys"]:
            assert_api.assert_key_exists(body, key)
        assert len(body["products"]) > 0

    @allure.story("Carts list is reachable")
    @allure.severity(allure.severity_level.NORMAL)
    def test_smoke_get_carts(
        self,
        orders_api: OrdersApi,
        products_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        response = orders_api.get_all(limit=5)
        assert_api.assert_status_code(response, 200)
        assert_api.assert_response_time(response)
        body = response.json()
        for key in products_data["carts_list_keys"]:
            assert_api.assert_key_exists(body, key)
