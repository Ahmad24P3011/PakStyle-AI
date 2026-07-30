"""PakStyle-AI — Streamlit shopping assistant UI."""

from collections import defaultdict

import streamlit as st

from config.config import get_settings
from graph.workflow import run_search
from models.product import Product
from utils.data_loader import get_available_brands
from utils.logging_config import setup_logging

setup_logging()

# Page configuration
st.set_page_config(
    page_title="PakStyle-AI",
    page_icon="👔",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Dark theme CSS
st.markdown(
    """
<style>
    .stApp {
        background-color: #0e1117;
        color: #fafafa;
    }
    .main-header {
        font-size: 2.4rem;
        font-weight: 700;
        background: linear-gradient(90deg, #00c9a7, #845ec2);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.25rem;
    }
    .sub-header {
        color: #a0a0a0;
        font-size: 1.05rem;
        margin-bottom: 1.5rem;
    }
    .product-card {
        background: #1a1d24;
        border: 1px solid #2d3139;
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 1rem;
        transition: border-color 0.2s;
    }
    .product-card:hover {
        border-color: #00c9a7;
    }
    .brand-header {
        color: #00c9a7;
        font-size: 1.4rem;
        font-weight: 600;
        border-bottom: 2px solid #2d3139;
        padding-bottom: 0.5rem;
        margin: 1.5rem 0 1rem 0;
    }
    .price-tag {
        color: #00c9a7;
        font-size: 1.2rem;
        font-weight: 700;
    }
    .badge {
        display: inline-block;
        background: #2d3139;
        color: #c0c0c0;
        padding: 0.15rem 0.6rem;
        border-radius: 20px;
        font-size: 0.8rem;
        margin-right: 0.4rem;
    }
    .summary-box {
        background: #1a1d24;
        border-left: 4px solid #845ec2;
        padding: 1rem 1.25rem;
        border-radius: 0 8px 8px 0;
        margin: 1rem 0;
    }
    div[data-testid="stSidebar"] {
        background-color: #161920;
    }
</style>
""",
    unsafe_allow_html=True,
)


def _sort_products(products: list[Product], sort_by: str) -> list[Product]:
    """Sort products based on user selection."""
    if sort_by == "Price: Low to High":
        return sorted(products, key=lambda p: p.price)
    if sort_by == "Price: High to Low":
        return sorted(products, key=lambda p: p.price, reverse=True)
    if sort_by == "Brand: A-Z":
        return sorted(products, key=lambda p: (p.brand, p.price))
    return products


def _render_product_card(product: Product) -> None:
    """Render a single product card."""
    col_img, col_info = st.columns([1, 2])
    with col_img:
        st.image(product.image, use_container_width=True)
    with col_info:
        st.markdown(f"**{product.name}**")
        st.markdown(f'<span class="price-tag">Rs. {product.price:,}</span>', unsafe_allow_html=True)
        st.markdown(
            f'<span class="badge">{product.condition.title()}</span>'
            f'<span class="badge">{product.gender.title()}</span>'
            f'<span class="badge">{product.category.title()}</span>',
            unsafe_allow_html=True,
        )
        st.caption(product.description[:120] + "..." if len(product.description) > 120 else product.description)
        st.link_button("View Product →", product.product_url, use_container_width=True)


def _render_grouped_products(products: list[Product]) -> None:
    """Render products grouped by brand."""
    grouped: dict[str, list[Product]] = defaultdict(list)
    for product in products:
        grouped[product.brand].append(product)

    for brand in sorted(grouped):
        st.markdown(f'<div class="brand-header">{brand}</div>', unsafe_allow_html=True)
        cols = st.columns(2)
        for idx, product in enumerate(grouped[brand]):
            with cols[idx % 2]:
                st.markdown('<div class="product-card">', unsafe_allow_html=True)
                _render_product_card(product)
                st.markdown("</div>", unsafe_allow_html=True)


def main() -> None:
    """Main Streamlit application entry point."""
    settings = get_settings()

    st.markdown('<p class="main-header">PakStyle-AI</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="sub-header">Your AI shopping assistant for Pakistani clothing brands</p>',
        unsafe_allow_html=True,
    )

    # Sidebar
    with st.sidebar:
        st.header("About")
        st.markdown(
            "Search across **10 Pakistani brands** using natural language. "
            "Powered by **LangGraph** and **GPT-4o mini**."
        )
        st.divider()
        st.subheader("Supported Brands")
        for brand in get_available_brands():
            st.markdown(f"• {brand}")
        st.divider()
        st.subheader("Example Queries")
        st.code("3 men's unstitched suits under Rs. 5000", language=None)
        st.code("Women's stitched lawn under Rs. 6000", language=None)
        st.code("Show me formal pret for women", language=None)

        if not settings.openai_api_key:
            st.error("Set OPENAI_API_KEY in your .env file to enable AI features.")

    # Search area
    col_query, col_btn = st.columns([5, 1])
    with col_query:
        query = st.text_input(
            "What are you looking for?",
            placeholder="e.g. I need 3 men's unstitched suits under Rs. 5000",
            label_visibility="collapsed",
        )
    with col_btn:
        search_clicked = st.button("Search", type="primary", use_container_width=True)

    sort_by = st.selectbox(
        "Sort results",
        ["Relevance (AI Ranked)", "Price: Low to High", "Price: High to Low", "Brand: A-Z"],
        label_visibility="collapsed",
    )

    if search_clicked and query.strip():
        if not settings.openai_api_key:
            st.warning("Please configure your OpenAI API key in `.env` before searching.")
            return

        with st.spinner("Searching across Pakistani brands..."):
            try:
                result = run_search(query.strip())
            except Exception as exc:
                st.error(f"Search failed: {exc}")
                return

        ai_summary = result.get("ai_summary", "")
        ranked: list[Product] = result.get("ranked_products", [])
        structured = result.get("structured_query")

        if structured:
            filter_cols = st.columns(4)
            if structured.budget:
                filter_cols[0].metric("Budget", f"Rs. {structured.budget:,}")
            if structured.gender:
                filter_cols[1].metric("Gender", structured.gender.title())
            if structured.condition:
                filter_cols[2].metric("Condition", structured.condition.title())
            filter_cols[3].metric("Quantity", structured.quantity)

        if ai_summary:
            st.markdown(f'<div class="summary-box">{ai_summary}</div>', unsafe_allow_html=True)

        sorted_products = _sort_products(ranked, sort_by)

        if sorted_products:
            st.subheader(f"Found {len(sorted_products)} products")
            _render_grouped_products(sorted_products)
        else:
            st.info("No products matched your criteria. Try adjusting your budget or filters.")

    elif search_clicked:
        st.warning("Please enter a search query.")


if __name__ == "__main__":
    main()
