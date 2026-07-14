"""
Products API tests — CRUD, schema, performance.
"""

from __future__ import annotations

from typing import Any

import allure
import pytest

from api.products_api import ProductsApi
from utils.assertions import ApiAssertions
from utils.faker_data import FakeDataFactory


@allure.epic("Products")
@allure.feature("Products CRUD")
@pytest.mark.products
@pytest.mark.regression
class TestProducts:
    @allure.story("Get all products")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_get_products(
        self,
        products_api: ProductsApi,
        products_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        response = products_api.get_all(limit=10)
        assert_api.assert_status_code(response, 200)
        assert_api.assert_response_time(response)
        body = response.json()
        for key in products_data["products_list_keys"]:
            assert_api.assert_key_exists(body, key)
        assert len(body["products"]) > 0

    @allure.story("Get product by ID")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.schema
    def test_get_product(
        self,
        products_api: ProductsApi,
        products_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        product_id = products_data["valid_product_id"]
        response = products_api.get_by_id(product_id)
        assert_api.assert_status_code(response, 200)
        assert_api.assert_response_time(response)
        body = response.json()
        assert_api.assert_json_value(body, "id", product_id)
        assert_api.assert_schema(body, "product_schema.json")

    @allure.story("Add product")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_add_product(
        self,
        products_api: ProductsApi,
        fake: FakeDataFactory,
        assert_api: ApiAssertions,
    ) -> None:
        payload = fake.product_payload()
        response = products_api.create(payload)
        assert_api.assert_status_code(response, (200, 201))
        assert_api.assert_response_time(response)
        body = response.json()
        assert_api.assert_key_exists(body, "id")
        assert_api.assert_json_value(body, "title", payload["title"])

    @allure.story("Update product")
    @allure.severity(allure.severity_level.NORMAL)
    def test_update_product(
        self,
        products_api: ProductsApi,
        products_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        product_id = products_data["valid_product_id"]
        payload = products_data["update_payload"]
        response = products_api.update(product_id, payload)
        assert_api.assert_status_code(response, 200)
        assert_api.assert_response_time(response)
        body = response.json()
        assert_api.assert_json_value(body, "id", product_id)
        assert_api.assert_json_value(body, "title", payload["title"])

    @allure.story("Delete product")
    @allure.severity(allure.severity_level.NORMAL)
    def test_delete_product(
        self,
        products_api: ProductsApi,
        products_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        product_id = products_data["valid_product_id"]
        response = products_api.delete_product(product_id)
        assert_api.assert_status_code(response, 200)
        assert_api.assert_response_time(response)
        body = response.json()
        assert_api.assert_key_exists(body, "id")

    @allure.story("Invalid product ID")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_invalid_product_id(
        self,
        products_api: ProductsApi,
        products_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        response = products_api.get_by_id(products_data["invalid_product_id"])
        assert_api.assert_status_code(response, (400, 404))

    @allure.story("Product response time under threshold")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.performance
    def test_product_response_time(
        self,
        products_api: ProductsApi,
        products_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        response = products_api.get_by_id(products_data["valid_product_id"])
        assert_api.assert_status_code(response, 200)
        assert_api.assert_response_time(response, threshold=2.0)
