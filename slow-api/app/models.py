"""Request/response schemas."""

from pydantic import BaseModel, Field


class ProductRec(BaseModel):
    id: str
    name: str
    category: str
    score: float  # relevance score 0–1


class RecommendationsResponse(BaseModel):
    user_id: str
    products: list[ProductRec] = Field(min_length=1)
    cached: bool  # for testing/observation: did this come from cache?
