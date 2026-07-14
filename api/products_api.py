"""Products API client — /products resources."""

from __future__ import annotations

from typing import Any, Mapping, Optional

import allure
from requests import Response

from api.base_api import BaseApiClient


class ProductsApi(BaseApiClient):
    """CRUD operations for DummyJSON Products API."""

    BASE_PATH = "/products"

    @allure.step("GET all products")
    def get_all(
        self,
        *,
        limit: Optional[int] = None,
        skip: Optional[int] = None,
    ) -> Response:
        params: dict[str, Any] = {}
        if limit is not None:
            params["limit"] = limit
        if skip is not None:
            params["skip"] = skip
        return self.get(self.BASE_PATH, params=params or None, authenticated=False)

    @allure.step("GET product by id={product_id}")
    def get_by_id(self, product_id: int | str) -> Response:
        return self.get(f"{self.BASE_PATH}/{product_id}", authenticated=False)

    @allure.step("POST add product")
    def create(self, payload: Mapping[str, Any]) -> Response:
        return self.post(f"{self.BASE_PATH}/add", json=dict(payload), authenticated=False)

    @allure.step("PUT update product id={product_id}")
    def update(self, product_id: int | str, payload: Mapping[str, Any]) -> Response:
        return self.put(
            f"{self.BASE_PATH}/{product_id}",
            json=dict(payload),
            authenticated=False,
        )

    @allure.step("DELETE product id={product_id}")
    def delete_product(self, product_id: int | str) -> Response:
        return self.delete(f"{self.BASE_PATH}/{product_id}", authenticated=False)
