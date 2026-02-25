"""Pydantic schemas for request/response validation."""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ProductBase(BaseModel):
    """Base product schema."""
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    price: float = Field(..., gt=0)
    stock: int = Field(default=0, ge=0)
    image_url: Optional[str] = None


class ProductCreate(ProductBase):
    """Schema for creating a product."""
    pass


class ProductResponse(ProductBase):
    """Schema for product response."""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class CartItemBase(BaseModel):
    """Base cart item schema."""
    product_id: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0)


class CartItemCreate(CartItemBase):
    """Schema for adding item to cart."""
    pass


class CartItemResponse(BaseModel):
    """Schema for cart item response."""
    id: int
    product_id: int
    quantity: int
    product: ProductResponse
    created_at: datetime

    class Config:
        from_attributes = True


class CartResponse(BaseModel):
    """Schema for cart response."""
    items: list[CartItemResponse]
    total_items: int
    subtotal: float


class CheckoutResponse(BaseModel):
    """Schema for checkout response."""
    order_id: int
    total_amount: float
    status: str
    message: str


class ErrorResponse(BaseModel):
    """Schema for error response."""
    detail: str


