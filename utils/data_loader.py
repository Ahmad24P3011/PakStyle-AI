"""Load product datasets from local JSON files."""

import json
from pathlib import Path

from config.config import get_settings
from models.product import Product
from utils.logging_config import get_logger

logger = get_logger(__name__)

BRAND_FILES: dict[str, str] = {
    "Khaadi": "khaadi.json",
    "Gul Ahmed": "gul_ahmed.json",
    "Saya": "saya.json",
    "Sapphire": "sapphire.json",
    "J.": "j_dot.json",
    "Zellbury": "zellbury.json",
    "Ethnic": "ethnic.json",
    "Maria.B": "maria_b.json",
    "Sana Safinaz": "sana_safinaz.json",
    "Beechtree": "beechtree.json",
}


def _data_path(filename: str) -> Path:
    """Resolve path to a dataset file."""
    return get_settings().data_dir / filename


def load_brand_products(brand: str) -> list[Product]:
    """Load products for a single brand."""
    filename = BRAND_FILES.get(brand)
    if not filename:
        logger.warning("Unknown brand requested: %s", brand)
        return []

    path = _data_path(filename)
    if not path.exists():
        logger.error("Dataset not found: %s", path)
        return []

    with path.open(encoding="utf-8") as handle:
        raw = json.load(handle)

    products = [Product.model_validate(item) for item in raw]
    logger.debug("Loaded %d products for %s", len(products), brand)
    return products


def load_all_products() -> list[Product]:
    """Load and merge products from every brand dataset."""
    all_products: list[Product] = []
    for brand in BRAND_FILES:
        all_products.extend(load_brand_products(brand))
    logger.info("Loaded %d total products across %d brands", len(all_products), len(BRAND_FILES))
    return all_products


def get_available_brands() -> list[str]:
    """Return list of supported brand names."""
    return list(BRAND_FILES.keys())
