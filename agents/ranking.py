"""Ranking agent — orders products by budget proximity and price."""

from models.product import Product, SearchQuery
from models.state import GraphState
from utils.logging_config import get_logger

logger = get_logger(__name__)


def rank_product_list(
    products: list[Product],
    structured: SearchQuery | None,
) -> list[Product]:
    """
    Rank products by closeness to budget (if set), then by lowest price.

    Products under budget are preferred; among those, closest to budget ranks higher
    (best value without wasting budget). Ties break on lower price.
    """
    budget = structured.budget if structured else None

    def sort_key(product: Product) -> tuple:
        if budget is not None:
            distance = abs(budget - product.price)
            return (distance, product.price)
        return (0, product.price)

    ranked = sorted(products, key=sort_key)
    limit = structured.quantity if structured else 20
    return ranked[:limit]


def rank_products(state: GraphState) -> dict:
    """Rank filtered products and trim to requested quantity."""
    structured = state.get("structured_query")
    filtered = state.get("filtered_products", [])

    ranked = rank_product_list(filtered, structured)
    logger.info("Ranked top %d products from %d candidates", len(ranked), len(filtered))
    return {"ranked_products": ranked}
