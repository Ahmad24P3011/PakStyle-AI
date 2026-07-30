"""Unit tests for filter agent logic."""

import pytest

from agents.filter import filter_product_list
from models.product import Product, SearchQuery


def _make_product(**overrides) -> Product:
    defaults = {
        "id": "test-001",
        "name": "Test Cotton Suit",
        "brand": "Khaadi",
        "category": "suit",
        "gender": "men",
        "condition": "unstitched",
        "price": 4500,
        "image": "https://example.com/img.jpg",
        "product_url": "https://example.com/product",
        "description": "Men's unstitched suit in premium cotton fabric.",
    }
    defaults.update(overrides)
    return Product(**defaults)


@pytest.fixture
def sample_products() -> list[Product]:
    return [
        _make_product(id="p1", price=4000, gender="men", condition="unstitched", category="suit"),
        _make_product(id="p2", price=6000, gender="men", condition="unstitched", category="suit"),
        _make_product(
            id="p3",
            name="Floral Lawn Dress",
            price=3500,
            gender="women",
            condition="stitched",
            category="lawn",
            description="Women's stitched lawn outfit with floral print.",
        ),
        _make_product(
            id="p4",
            price=4800,
            gender="men",
            condition="stitched",
            category="kurta",
            description="Men's stitched kurta in cotton blend.",
        ),
        _make_product(id="p5", price=4800, gender="men", condition="unstitched", category="suit"),
    ]


class TestFilterProducts:
    def test_filter_by_budget(self, sample_products: list[Product]) -> None:
        query = SearchQuery(budget=5000, quantity=5)
        result = filter_product_list(sample_products, query)
        assert all(p.price <= 5000 for p in result)
        assert len(result) == 4

    def test_filter_by_gender(self, sample_products: list[Product]) -> None:
        query = SearchQuery(gender="women", quantity=5)
        result = filter_product_list(sample_products, query)
        assert all(p.gender == "women" for p in result)
        assert len(result) == 1

    def test_filter_by_condition(self, sample_products: list[Product]) -> None:
        query = SearchQuery(condition="unstitched", quantity=5)
        result = filter_product_list(sample_products, query)
        assert all(p.condition == "unstitched" for p in result)
        assert len(result) == 3

    def test_filter_combined(self, sample_products: list[Product]) -> None:
        query = SearchQuery(
            budget=5000,
            gender="men",
            condition="unstitched",
            category="suit",
            quantity=3,
        )
        result = filter_product_list(sample_products, query)
        assert len(result) == 2
        assert result[0].id == "p1"
        assert result[1].id == "p5"

    def test_filter_by_keywords(self, sample_products: list[Product]) -> None:
        query = SearchQuery(keywords=["lawn"], quantity=5)
        result = filter_product_list(sample_products, query)
        assert len(result) == 1
        assert result[0].id == "p3"

    def test_no_filters_returns_all(self, sample_products: list[Product]) -> None:
        query = SearchQuery(quantity=10)
        result = filter_product_list(sample_products, query)
        assert len(result) == len(sample_products)
