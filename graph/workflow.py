"""LangGraph workflow definition."""

from langgraph.graph import END, START, StateGraph

from agents.filter import filter_products
from agents.formatter import format_response
from agents.planner import plan_query
from agents.ranking import rank_products
from agents.search import search_products
from models.state import GraphState
from utils.logging_config import get_logger

logger = get_logger(__name__)


def build_graph():
    """Construct and compile the PakStyle-AI LangGraph workflow."""
    workflow = StateGraph(GraphState)

    workflow.add_node("planner", plan_query)
    workflow.add_node("search", search_products)
    workflow.add_node("filter", filter_products)
    workflow.add_node("ranking", rank_products)
    workflow.add_node("formatter", format_response)

    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "search")
    workflow.add_edge("search", "filter")
    workflow.add_edge("filter", "ranking")
    workflow.add_edge("ranking", "formatter")
    workflow.add_edge("formatter", END)

    compiled = workflow.compile()
    logger.info("LangGraph workflow compiled successfully")
    return compiled


def run_search(query: str) -> GraphState:
    """Execute the full search pipeline for a natural language query."""
    graph = build_graph()
    initial_state: GraphState = {"original_query": query}
    result = graph.invoke(initial_state)
    return result
