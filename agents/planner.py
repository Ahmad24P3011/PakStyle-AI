"""Planner agent — extracts structured search parameters from natural language."""

from langchain_openai import ChatOpenAI

from config.config import get_settings
from models.product import SearchQuery
from models.state import GraphState
from utils.logging_config import get_logger

logger = get_logger(__name__)

PLANNER_SYSTEM_PROMPT = """You are PakStyle-AI, an expert shopping assistant for Pakistani clothing brands.

Extract structured search parameters from the user's natural language query.

Rules:
- budget: maximum price in PKR (Pakistani Rupees). Convert "Rs", "PKR", "rupees" to integer.
- gender: one of "men", "women", or "unisex". Infer from context (e.g. "men's" -> "men").
- condition: "stitched" or "unstitched" if mentioned, otherwise null.
- quantity: how many products the user wants. Default to 5 if not specified.
- category: clothing type if mentioned (suit, lawn, kurta, shalwar kameez, pret, etc.).
- keywords: extra relevant words for search (fabrics, occasions, colors).

Examples:
- "3 men's unstitched suits under Rs. 5000" -> budget=5000, gender=men, condition=unstitched, quantity=3, category=suit
- "Show me women's stitched lawn" -> gender=women, condition=stitched, category=lawn
"""


def _get_llm() -> ChatOpenAI:
    settings = get_settings()
    return ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        temperature=settings.temperature,
    )


def plan_query(state: GraphState) -> dict:
    """Use GPT structured output to parse the user's shopping query."""
    query = state.get("original_query", "")
    logger.info("Planning query: %s", query)

    llm = _get_llm().with_structured_output(SearchQuery)
    structured = llm.invoke(
        [
            {"role": "system", "content": PLANNER_SYSTEM_PROMPT},
            {"role": "user", "content": query},
        ]
    )

    if not isinstance(structured, SearchQuery):
        structured = SearchQuery.model_validate(structured)

    logger.info(
        "Extracted — budget=%s gender=%s condition=%s quantity=%s category=%s",
        structured.budget,
        structured.gender,
        structured.condition,
        structured.quantity,
        structured.category,
    )
    return {"structured_query": structured}
