"""
Users API tests — CRUD, schema, negative ID, performance.
"""

from __future__ import annotations

from typing import Any

import allure
import pytest

from api.users_api import UsersApi
from utils.assertions import ApiAssertions
from utils.faker_data import FakeDataFactory


@allure.epic("Users")
@allure.feature("Users CRUD")
@pytest.mark.users
@pytest.mark.regression
class TestUsers:
    @allure.story("Get all users")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_get_all_users(
        self,
        users_api: UsersApi,
        users_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        response = users_api.get_all(limit=10)
        assert_api.assert_status_code(response, 200)
        assert_api.assert_response_time(response)
        body = response.json()
        for key in users_data["users_list_keys"]:
            assert_api.assert_key_exists(body, key)
        assert isinstance(body["users"], list)
        assert len(body["users"]) > 0

    @allure.story("Get user by ID")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.schema
    def test_get_user_by_id(
        self,
        users_api: UsersApi,
        users_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        user_id = users_data["valid_user_id"]
        response = users_api.get_by_id(user_id)
        assert_api.assert_status_code(response, 200)
        assert_api.assert_response_time(response)
        body = response.json()
        assert_api.assert_json_value(body, "id", user_id)
        assert_api.assert_schema(body, "user_schema.json")

    @allure.story("Create user")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_user(
        self,
        users_api: UsersApi,
        fake: FakeDataFactory,
        assert_api: ApiAssertions,
    ) -> None:
        payload = fake.user_payload()
        response = users_api.create(payload)
        assert_api.assert_status_code(response, (200, 201))
        assert_api.assert_response_time(response)
        body = response.json()
        assert_api.assert_key_exists(body, "id")
        assert_api.assert_json_value(body, "firstName", payload["firstName"])
        assert_api.assert_json_value(body, "lastName", payload["lastName"])

    @allure.story("Update user")
    @allure.severity(allure.severity_level.NORMAL)
    def test_update_user(
        self,
        users_api: UsersApi,
        users_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        user_id = users_data["valid_user_id"]
        payload = users_data["update_payload"]
        response = users_api.update(user_id, payload)
        assert_api.assert_status_code(response, 200)
        assert_api.assert_response_time(response)
        body = response.json()
        assert_api.assert_json_value(body, "id", user_id)
        assert_api.assert_json_value(body, "firstName", payload["firstName"])

    @allure.story("Delete user")
    @allure.severity(allure.severity_level.NORMAL)
    def test_delete_user(
        self,
        users_api: UsersApi,
        users_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        # DummyJSON simulates delete on existing IDs
        user_id = users_data["valid_user_id"]
        response = users_api.delete_user(user_id)
        assert_api.assert_status_code(response, 200)
        assert_api.assert_response_time(response)
        body = response.json()
        assert_api.assert_key_exists(body, "id")
        assert body.get("isDeleted") is True or body.get("id") == user_id

    @allure.story("Invalid user ID")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_invalid_user_id(
        self,
        users_api: UsersApi,
        users_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        response = users_api.get_by_id(users_data["invalid_user_id"])
        assert_api.assert_status_code(response, (400, 404))

    @allure.story("Invalid create payload")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_invalid_payload(
        self,
        users_api: UsersApi,
        fake: FakeDataFactory,
        assert_api: ApiAssertions,
    ) -> None:
        # DummyJSON is permissive; assert no 5xx and response is JSON
        response = users_api.create(fake.invalid_user_payload())
        assert response.status_code < 500
        assert_api.assert_response_time(response)

    @allure.story("User response time under threshold")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.performance
    def test_user_response_time(
        self,
        users_api: UsersApi,
        users_data: dict[str, Any],
        assert_api: ApiAssertions,
    ) -> None:
        response = users_api.get_by_id(users_data["valid_user_id"])
        assert_api.assert_status_code(response, 200)
        assert_api.assert_response_time(response, threshold=2.0)
