"""Formatter agent — produces AI summary and structured product list."""

from langchain_openai import ChatOpenAI

from config.config import get_settings
from models.product import Product
from models.state import GraphState
from utils.logging_config import get_logger

logger = get_logger(__name__)

FORMATTER_SYSTEM_PROMPT = """You are PakStyle-AI, a friendly shopping assistant for Pakistani clothing brands.

Write a concise, helpful summary (2-4 sentences) for the user's search results.
Mention how many products were found, key filters applied, price range, and brands represented.
If no products match, suggest relaxing budget or filters.
Use PKR for prices. Be warm and professional."""


def _format_product_block(products: list[Product]) -> str:
    """Build a markdown product listing grouped by brand."""
    if not products:
        return "_No products matched your search criteria._"

    by_brand: dict[str, list[Product]] = {}
    for product in products:
        by_brand.setdefault(product.brand, []).append(product)

    lines: list[str] = []
    for brand in sorted(by_brand):
        lines.append(f"### {brand}")
        for product in by_brand[brand]:
            lines.append(
                f"- **{product.name}** — Rs. {product.price:,} | "
                f"{product.condition.title()} | {product.gender.title()} | "
                f"[View product]({product.product_url})"
            )
        lines.append("")
    return "\n".join(lines)


def _build_product_context(products: list[Product]) -> str:
    """Compact product list for LLM context."""
    if not products:
        return "No products found."
    rows = []
    for p in products[:15]:
        rows.append(
            f"- {p.name} ({p.brand}): Rs.{p.price}, {p.condition}, {p.gender}"
        )
    return "\n".join(rows)


def _get_llm() -> ChatOpenAI:
    settings = get_settings()
    return ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        temperature=settings.temperature,
    )


def format_response(state: GraphState) -> dict:
    """Generate AI summary and final markdown response."""
    query = state.get("original_query", "")
    structured = state.get("structured_query")
    ranked = state.get("ranked_products", [])

    llm = _get_llm()
    filters_desc = ""
    if structured:
        parts = []
        if structured.budget:
            parts.append(f"budget ≤ Rs. {structured.budget:,}")
        if structured.gender:
            parts.append(f"gender: {structured.gender}")
        if structured.condition:
            parts.append(f"condition: {structured.condition}")
        if structured.category:
            parts.append(f"category: {structured.category}")
        filters_desc = ", ".join(parts) if parts else "no specific filters"

    summary_response = llm.invoke(
        [
            {"role": "system", "content": FORMATTER_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"User query: {query}\n"
                    f"Filters: {filters_desc}\n"
                    f"Results ({len(ranked)} products):\n"
                    f"{_build_product_context(ranked)}"
                ),
            },
        ]
    )
    ai_summary = (
        summary_response.content
        if hasattr(summary_response, "content")
        else str(summary_response)
    )

    product_block = _format_product_block(ranked)
    final_response = f"{ai_summary}\n\n---\n\n## Recommended Products\n\n{product_block}"

    logger.info("Formatted response with %d products", len(ranked))
    return {"ai_summary": ai_summary, "final_response": final_response}
