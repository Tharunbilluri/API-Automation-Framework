"""Users API client — /users resources."""

from __future__ import annotations

from typing import Any, Mapping, Optional

import allure
from requests import Response

from api.base_api import BaseApiClient


class UsersApi(BaseApiClient):
    """CRUD operations for DummyJSON Users API."""

    BASE_PATH = "/users"

    @allure.step("GET all users")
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

    @allure.step("GET user by id={user_id}")
    def get_by_id(self, user_id: int | str) -> Response:
        return self.get(f"{self.BASE_PATH}/{user_id}", authenticated=False)

    @allure.step("POST create user")
    def create(self, payload: Mapping[str, Any]) -> Response:
        return self.post(f"{self.BASE_PATH}/add", json=dict(payload), authenticated=False)

    @allure.step("PUT update user id={user_id}")
    def update(self, user_id: int | str, payload: Mapping[str, Any]) -> Response:
        return self.put(
            f"{self.BASE_PATH}/{user_id}",
            json=dict(payload),
            authenticated=False,
        )

    @allure.step("DELETE user id={user_id}")
    def delete_user(self, user_id: int | str) -> Response:
        return self.delete(f"{self.BASE_PATH}/{user_id}", authenticated=False)
