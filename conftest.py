"""Root pytest fixtures, hooks, and shared test data."""

from __future__ import annotations

from typing import Any, Generator

import allure
import pytest

from api.auth_api import AuthApi
from api.orders_api import OrdersApi
from api.products_api import ProductsApi
from api.users_api import UsersApi
from config.settings import settings
from utils.assertions import ApiAssertions, assertions
from utils.faker_data import FakeDataFactory, faker_data
from utils.json_reader import JsonReader, json_reader
from utils.logger import get_logger

logger = get_logger(__name__)


def pytest_configure(config: pytest.Config) -> None:
    """Ensure report / log directories exist before the run."""
    settings.html_report_dir.mkdir(parents=True, exist_ok=True)
    settings.allure_results_dir.mkdir(parents=True, exist_ok=True)
    settings.logs_dir.mkdir(parents=True, exist_ok=True)
    logger.info(
        "Pytest session starting | env=%s | base_url=%s",
        settings.environment,
        settings.base_url,
    )


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(
    item: pytest.Item,
    call: pytest.CallInfo,
) -> Generator[None, Any, None]:
    """Attach latest log file to Allure on test failure."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        latest_log = settings.logs_dir / "latest.log"
        if latest_log.exists():
            allure.attach.file(
                str(latest_log),
                name="failure_log",
                attachment_type=allure.attachment_type.TEXT,
            )


@pytest.fixture(scope="session")
def data_reader() -> JsonReader:
    return json_reader


@pytest.fixture(scope="session")
def fake() -> FakeDataFactory:
    return faker_data


@pytest.fixture(scope="session")
def assert_api() -> ApiAssertions:
    return assertions


@pytest.fixture(scope="session")
def login_data(data_reader: JsonReader) -> dict[str, Any]:
    return data_reader.load("login.json")


@pytest.fixture(scope="session")
def users_data(data_reader: JsonReader) -> dict[str, Any]:
    return data_reader.load("users.json")


@pytest.fixture(scope="session")
def products_data(data_reader: JsonReader) -> dict[str, Any]:
    return data_reader.load("products.json")


@pytest.fixture
def auth_api() -> Generator[AuthApi, None, None]:
    client = AuthApi()
    yield client
    client.close()


@pytest.fixture
def users_api() -> Generator[UsersApi, None, None]:
    client = UsersApi()
    yield client
    client.close()


@pytest.fixture
def products_api() -> Generator[ProductsApi, None, None]:
    client = ProductsApi()
    yield client
    client.close()


@pytest.fixture
def orders_api() -> Generator[OrdersApi, None, None]:
    client = OrdersApi()
    yield client
    client.close()
