"""Generate realistic sample product datasets for all Pakistani clothing brands."""

import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

BRANDS = {
    "Khaadi": "khaadi",
    "Gul Ahmed": "gul_ahmed",
    "Saya": "saya",
    "Sapphire": "sapphire",
    "J.": "j_dot",
    "Zellbury": "zellbury",
    "Ethnic": "ethnic",
    "Maria.B": "maria_b",
    "Sana Safinaz": "sana_safinaz",
    "Beechtree": "beechtree",
}

# (name_suffix, category, gender, condition, price_range)
PRODUCT_TEMPLATES = [
    ("Classic Lawn 3-Piece", "lawn", "women", "unstitched", (3500, 6500)),
    ("Premium Embroidered Suit", "suit", "women", "unstitched", (5500, 12000)),
    ("Digital Print Kurta", "kurta", "women", "stitched", (2500, 4500)),
    ("Men's Unstitched Suit", "suit", "men", "unstitched", (4500, 8500)),
    ("Men's Kurta Shalwar", "shalwar kameez", "men", "stitched", (3500, 7000)),
    ("Formal Pret Collection", "pret", "women", "stitched", (4000, 9000)),
    ("Winter Khaddar 2-Piece", "khaddar", "women", "unstitched", (3000, 5500)),
    ("Men's Waistcoat Set", "waistcoat", "men", "stitched", (6000, 11000)),
    ("Chiffon Party Wear", "party wear", "women", "unstitched", (8000, 15000)),
    ("Boys Kurta Shalwar", "shalwar kameez", "men", "stitched", (2000, 3500)),
    ("Linen Summer Collection", "linen", "women", "unstitched", (4000, 7500)),
    ("Men's Cotton Kurta", "kurta", "men", "stitched", (2800, 4800)),
    ("Festive Embroidered Lawn", "lawn", "women", "unstitched", (5000, 9500)),
    ("Men's Unstitched Kurta Fabric", "kurta", "men", "unstitched", (2200, 4200)),
    ("Cambric Printed Suit", "cambric", "women", "unstitched", (3200, 5800)),
    ("Men's Formal Suit 2-Piece", "suit", "men", "unstitched", (5000, 9500)),
    ("Silk Dupatta Set", "dupatta", "women", "stitched", (3500, 6000)),
    ("Men's Casual Shalwar Kameez", "shalwar kameez", "men", "stitched", (3200, 5500)),
]

DESCRIPTIONS = [
    "Premium quality fabric with elegant prints, perfect for everyday and festive wear.",
    "Soft breathable material with intricate embroidery detailing.",
    "Contemporary design inspired by Pakistani heritage and modern trends.",
    "Ideal for Eid, weddings, and special occasions across seasons.",
    "Comfortable fit with durable stitching and vibrant color palette.",
    "Latest collection featuring premium lawn and cambric fabrics.",
    "Classic silhouette with refined finishing for a polished look.",
    "Versatile outfit suitable for both casual outings and formal events.",
]

FABRICS = ["Lawn", "Cambric", "Khaddar", "Linen", "Cotton", "Chiffon", "Silk", "Karandi"]
COLORS = ["Ivory", "Maroon", "Navy", "Emerald", "Blush", "Charcoal", "Teal", "Gold", "Peach", "Black"]


def generate_products(brand: str, slug: str, count: int = 18) -> list[dict]:
    """Generate realistic products for a brand."""
    products = []
    base_url = f"https://www.{slug.replace('_', '')}.com.pk/product"

    for i in range(count):
        template = PRODUCT_TEMPLATES[i % len(PRODUCT_TEMPLATES)]
        name_suffix, category, gender, condition, (low, high) = template
        step = (high - low) // 5
        price = low + (i % 6) * max(step, 200)
        if price > high:
            price = high - (i % 3) * 200

        fabric = FABRICS[i % len(FABRICS)]
        color = COLORS[i % len(COLORS)]
        product_id = f"{slug}-{i + 1:03d}"
        name = f"{brand} {fabric} {name_suffix} — {color}"

        products.append(
            {
                "id": product_id,
                "name": name,
                "brand": brand,
                "category": category,
                "gender": gender,
                "condition": condition,
                "price": price,
                "image": f"https://images.example.com/{slug}/{product_id}.jpg",
                "product_url": f"{base_url}/{product_id}",
                "description": (
                    f"{DESCRIPTIONS[i % len(DESCRIPTIONS)]} "
                    f"{fabric} {category} in {color} by {brand}."
                ),
            }
        )
    return products


def main() -> None:
    for brand, slug in BRANDS.items():
        products = generate_products(brand, slug)
        path = DATA_DIR / f"{slug}.json"
        with path.open("w", encoding="utf-8") as f:
            json.dump(products, f, indent=2, ensure_ascii=False)
        print(f"Wrote {len(products)} products to {path.name}")


if __name__ == "__main__":
    main()
