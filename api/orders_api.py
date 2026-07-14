"""Orders / Carts API client — DummyJSON carts."""

from __future__ import annotations

from typing import Any, Optional

import allure
from requests import Response

from api.base_api import BaseApiClient


class OrdersApi(BaseApiClient):
    """Read operations for DummyJSON Carts API."""

    BASE_PATH = "/carts"

    @allure.step("GET all carts")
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

    @allure.step("GET cart by id={cart_id}")
    def get_by_id(self, cart_id: int | str) -> Response:
        return self.get(f"{self.BASE_PATH}/{cart_id}", authenticated=False)
