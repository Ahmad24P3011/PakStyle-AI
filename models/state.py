"""LangGraph state definition."""

from typing import Annotated, TypedDict

from langgraph.graph.message import add_messages

from models.product import Product, SearchQuery


class GraphState(TypedDict, total=False):
    """Strongly typed state passed through the LangGraph workflow."""

    original_query: str
    structured_query: SearchQuery
    all_products: list[Product]
    filtered_products: list[Product]
    ranked_products: list[Product]
    ai_summary: str
    final_response: str
    messages: Annotated[list, add_messages]
