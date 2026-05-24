"""
Pydantic schemas for Product API requests and responses.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from uuid import UUID


class ProductBase(BaseModel):
    """Base product schema with common fields."""
    product_name: str = Field(..., min_length=1, max_length=255)
    manufacturer: Optional[str] = Field(None, max_length=255)
    active_ingredient: Optional[str] = Field(None, max_length=255)
    strength: Optional[str] = Field(None, max_length=100)
    schedule: Optional[str] = Field(None, max_length=50)
    registration_number: Optional[str] = Field(None, max_length=100)
    regulatory_approved: bool = False


class ProductCreate(ProductBase):
    """Schema for creating a new product."""
    pass


class ProductUpdate(BaseModel):
    """Schema for updating an existing product."""
    product_name: Optional[str] = Field(None, min_length=1, max_length=255)
    manufacturer: Optional[str] = Field(None, max_length=255)
    active_ingredient: Optional[str] = Field(None, max_length=255)
    strength: Optional[str] = Field(None, max_length=100)
    schedule: Optional[str] = Field(None, max_length=50)
    registration_number: Optional[str] = Field(None, max_length=100)
    regulatory_approved: Optional[bool] = None


class ProductResponse(ProductBase):
    """Schema for product API responses."""
    id: UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ProductListResponse(BaseModel):
    """Schema for paginated product list responses."""
    items: list[ProductResponse]
    total: int
    page: int
    page_size: int
    pages: int

# Made with Bob
