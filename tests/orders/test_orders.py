"""
Orders / Carts API tests (DummyJSON carts).
"""

from __future__ import annotations

from typing import Any

import allure
import pytest

from api.orders_api import OrdersApi
from utils.assertions import ApiAssertions


@allure.epic("Orders")
@allure.feature("Carts")
@pytest.mark.orders
@pytest.mark.regression
class TestOrdersCarts:
    @allure.story("Get all carts")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_get_all_carts(
        self,
        orders_api: OrdersApi,
        products_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        response = orders_api.get_all(limit=10)
        assert_api.assert_status_code(response, 200)
        assert_api.assert_response_time(response)
        body = response.json()
        for key in products_data["carts_list_keys"]:
            assert_api.assert_key_exists(body, key)
        assert isinstance(body["carts"], list)

    @allure.story("Get cart by ID")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.schema
    def test_get_cart(
        self,
        orders_api: OrdersApi,
        products_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        cart_id = products_data["valid_cart_id"]
        response = orders_api.get_by_id(cart_id)
        assert_api.assert_status_code(response, 200)
        assert_api.assert_response_time(response)
        body = response.json()
        assert_api.assert_json_value(body, "id", cart_id)
        assert_api.assert_schema(body, "order_schema.json")

    @allure.story("Invalid cart ID")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_invalid_cart_id(
        self,
        orders_api: OrdersApi,
        products_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        response = orders_api.get_by_id(products_data["invalid_cart_id"])
        assert_api.assert_status_code(response, (400, 404))

    @allure.story("Cart response time under threshold")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.performance
    def test_cart_response_time(
        self,
        orders_api: OrdersApi,
        products_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        response = orders_api.get_by_id(products_data["valid_cart_id"])
        assert_api.assert_status_code(response, 200)
        assert_api.assert_response_time(response, threshold=2.0)
