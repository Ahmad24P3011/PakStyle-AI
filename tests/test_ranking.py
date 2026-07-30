"""Unit tests for ranking agent logic."""

import pytest

from agents.ranking import rank_product_list
from models.product import Product, SearchQuery


def _make_product(product_id: str, price: int) -> Product:
    return Product(
        id=product_id,
        name=f"Product {product_id}",
        brand="Khaadi",
        category="suit",
        gender="men",
        condition="unstitched",
        price=price,
        image="https://example.com/img.jpg",
        product_url="https://example.com/product",
        description="Test product",
    )


@pytest.fixture
def priced_products() -> list[Product]:
    return [
        _make_product("a", 3000),
        _make_product("b", 4500),
        _make_product("c", 4800),
        _make_product("d", 5200),
        _make_product("e", 6000),
    ]


class TestRankProducts:
    def test_rank_by_budget_proximity(self, priced_products: list[Product]) -> None:
        query = SearchQuery(budget=5000, quantity=3)
        result = rank_product_list(priced_products, query)
        assert len(result) == 3
        # Closest to 5000: 4800, then 5200, then 4500
        assert result[0].id == "c"
        assert result[1].id == "d"
        assert result[2].id == "b"

    def test_rank_by_lowest_price_without_budget(self, priced_products: list[Product]) -> None:
        query = SearchQuery(quantity=3)
        result = rank_product_list(priced_products, query)
        assert [p.price for p in result] == [3000, 4500, 4800]

    def test_respects_quantity_limit(self, priced_products: list[Product]) -> None:
        query = SearchQuery(budget=5000, quantity=2)
        result = rank_product_list(priced_products, query)
        assert len(result) == 2

    def test_empty_list(self) -> None:
        query = SearchQuery(budget=5000, quantity=5)
        result = rank_product_list([], query)
        assert result == []

    def test_null_structured_defaults_quantity(self, priced_products: list[Product]) -> None:
        result = rank_product_list(priced_products, None)
        assert len(result) == 5
