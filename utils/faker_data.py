"""Faker-based dynamic test data factory."""

from __future__ import annotations

from typing import Any

from faker import Faker

_fake = Faker()
Faker.seed(42)


class FakeDataFactory:
    """Generate payloads for DummyJSON user / product flows."""

    @staticmethod
    def user_payload(**overrides: Any) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "firstName": _fake.first_name(),
            "lastName": _fake.last_name(),
            "age": _fake.random_int(min=18, max=80),
            "email": _fake.unique.email(),
            "username": _fake.unique.user_name()[:12],
            "password": _fake.password(length=12),
            "phone": _fake.phone_number(),
            "birthDate": _fake.date_of_birth(minimum_age=18, maximum_age=80).isoformat(),
        }
        payload.update(overrides)
        return payload

    @staticmethod
    def product_payload(**overrides: Any) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "title": _fake.catch_phrase(),
            "description": _fake.sentence(nb_words=12),
            "price": round(_fake.pyfloat(left_digits=3, right_digits=2, positive=True), 2),
            "discountPercentage": round(
                _fake.pyfloat(min_value=0, max_value=30, right_digits=2), 2
            ),
            "rating": round(_fake.pyfloat(min_value=1, max_value=5, right_digits=2), 2),
            "stock": _fake.random_int(min=1, max=500),
            "brand": _fake.company(),
            "category": _fake.random_element(
                elements=("smartphones", "laptops", "fragrances", "groceries", "furniture")
            ),
        }
        payload.update(overrides)
        return payload

    @staticmethod
    def invalid_user_payload() -> dict[str, Any]:
        return {
            "firstName": 12345,
            "lastName": None,
            "age": "not-a-number",
            "email": "not-an-email",
        }


faker_data = FakeDataFactory()
