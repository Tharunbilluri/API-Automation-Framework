"""
Regression — cross-cutting negative & schema scenarios.
"""

from __future__ import annotations

from typing import Any

import allure
import pytest

from api.base_api import BaseApiClient
from api.products_api import ProductsApi
from api.users_api import UsersApi
from utils.assertions import ApiAssertions


@allure.epic("Regression")
@allure.feature("Negative & Schema")
@pytest.mark.regression
class TestRegressionExtras:
    @allure.story("Invalid endpoint returns 404")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_invalid_endpoint(self, assert_api: ApiAssertions) -> None:
        client = BaseApiClient()
        response = client.get("/this-endpoint-does-not-exist-xyz", authenticated=False)
        assert_api.assert_status_code(response, 404)
        client.close()

    @allure.story("Validate user list item schema")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.schema
    def test_validate_user_schema_from_list(
        self,
        users_api: UsersApi,
        assert_api: ApiAssertions,
    ) -> None:
        response = users_api.get_all(limit=1)
        assert_api.assert_status_code(response, 200)
        users = response.json()["users"]
        assert len(users) >= 1
        assert_api.assert_schema(users[0], "user_schema.json")

    @allure.story("Validate product list item schema")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.schema
    def test_validate_product_schema_from_list(
        self,
        products_api: ProductsApi,
        assert_api: ApiAssertions,
    ) -> None:
        response = products_api.get_all(limit=1)
        assert_api.assert_status_code(response, 200)
        products = response.json()["products"]
        assert len(products) >= 1
        assert_api.assert_schema(products[0], "product_schema.json")

    @allure.story("List endpoints respond under 2 seconds")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.performance
    def test_list_endpoints_performance(
        self,
        users_api: UsersApi,
        products_api: ProductsApi,
        assert_api: ApiAssertions,
    ) -> None:
        for response in (users_api.get_all(limit=5), products_api.get_all(limit=5)):
            assert_api.assert_status_code(response, 200)
            assert_api.assert_response_time(response, threshold=2.0)
