"""Search agent — loads products from all brand datasets asynchronously."""

import asyncio

from models.product import Product
from models.state import GraphState
from utils.data_loader import BRAND_FILES, load_brand_products
from utils.logging_config import get_logger

logger = get_logger(__name__)


async def _load_brand_async(brand: str) -> list[Product]:
    """Load a single brand dataset in a thread pool."""
    return await asyncio.to_thread(load_brand_products, brand)


async def _parallel_search() -> list[Product]:
    """Search all brand datasets in parallel."""
    tasks = [_load_brand_async(brand) for brand in BRAND_FILES]
    results = await asyncio.gather(*tasks)
    merged: list[Product] = []
    for brand_products in results:
        merged.extend(brand_products)
    return merged


def search_products(state: GraphState) -> dict:
    """Parallel search node — merges products from every brand JSON file."""
    logger.info("Starting parallel search across %d brands", len(BRAND_FILES))
    products = asyncio.run(_parallel_search())
    logger.info("Merged %d products from all brands", len(products))
    return {"all_products": products}
