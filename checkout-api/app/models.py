"""Request/response schemas."""

from pydantic import BaseModel, Field


class OrderItemIn(BaseModel):
    sku: str
    qty: int = Field(gt=0)


class CreateOrderRequest(BaseModel):
    customerId: str
    items: list[OrderItemIn] = Field(min_length=1)


class OrderItemOut(BaseModel):
    sku: str
    name: str
    qty: int
    unit_price_cents: int


class OrderOut(BaseModel):
    orderId: str
    customerId: str
    items: list[OrderItemOut]
    total_cents: int
    status: str
    created_at: str
