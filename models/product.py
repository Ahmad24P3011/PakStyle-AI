"""Product and search query models."""

from typing import Literal

from pydantic import BaseModel, Field


Gender = Literal["men", "women", "unisex"]
Condition = Literal["stitched", "unstitched"]


class Product(BaseModel):
    """A clothing product from a Pakistani brand catalog."""

    id: str
    name: str
    brand: str
    category: str
    gender: Gender
    condition: Condition
    price: int = Field(ge=0, description="Price in PKR")
    image: str
    product_url: str
    description: str


class SearchQuery(BaseModel):
    """Structured representation of a natural language shopping query."""

    budget: int | None = Field(
        default=None,
        ge=0,
        description="Maximum budget in PKR",
    )
    gender: Gender | None = Field(
        default=None,
        description="Target gender for clothing",
    )
    condition: Condition | None = Field(
        default=None,
        description="Stitched or unstitched preference",
    )
    quantity: int = Field(
        default=5,
        ge=1,
        le=50,
        description="Number of products to return",
    )
    category: str | None = Field(
        default=None,
        description="Optional category hint (e.g. suit, lawn, kurta)",
    )
    keywords: list[str] = Field(
        default_factory=list,
        description="Additional search keywords extracted from the query",
    )
