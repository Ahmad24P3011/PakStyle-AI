"""Filter agent — applies budget, gender, condition, and keyword filters."""

from models.product import Product, SearchQuery
from models.state import GraphState
from utils.logging_config import get_logger

logger = get_logger(__name__)


def _matches_keywords(product: Product, keywords: list[str]) -> bool:
    """Return True if product matches any keyword in name, category, or description."""
    if not keywords:
        return True
    haystack = " ".join(
        [product.name, product.category, product.description, product.brand]
    ).lower()
    return any(keyword.lower() in haystack for keyword in keywords)


def _matches_category(product: Product, category: str | None) -> bool:
    """Return True if product matches the requested category."""
    if not category:
        return True
    needle = category.lower()
    return needle in product.category.lower() or needle in product.name.lower()


def filter_product_list(
    products: list[Product],
    structured: SearchQuery,
) -> list[Product]:
    """
    Filter products by structured query constraints.

    Applies budget ceiling, gender, condition, category, and keyword matching.
    """
    filtered: list[Product] = []
    for product in products:
        if structured.budget is not None and product.price > structured.budget:
            continue
        if structured.gender is not None and product.gender != structured.gender:
            if not (structured.gender == "unisex" or product.gender == "unisex"):
                continue
        if structured.condition is not None and product.condition != structured.condition:
            continue
        if not _matches_category(product, structured.category):
            continue
        if not _matches_keywords(product, structured.keywords):
            continue
        filtered.append(product)
    return filtered


def filter_products(state: GraphState) -> dict:
    """Filter merged products using extracted query parameters."""
    structured = state.get("structured_query")
    all_products = state.get("all_products", [])

    if structured is None:
        logger.warning("No structured query found; returning all products")
        return {"filtered_products": all_products}

    filtered = filter_product_list(all_products, structured)
    logger.info(
        "Filtered %d -> %d products (budget=%s, gender=%s, condition=%s)",
        len(all_products),
        len(filtered),
        structured.budget,
        structured.gender,
        structured.condition,
    )
    return {"filtered_products": filtered}
