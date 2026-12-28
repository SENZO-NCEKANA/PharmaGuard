"""
Product database model.
"""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, String
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base


class Product(Base):
    """Product model for pharmaceutical products."""

    __tablename__ = "products"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_name = Column(String(255), nullable=False, index=True)
    manufacturer = Column(String(255), nullable=True)
    active_ingredient = Column(String(255), nullable=True)
    strength = Column(String(100), nullable=True)
    schedule = Column(String(50), nullable=True)
    registration_number = Column(String(100), unique=True, nullable=True)
    regulatory_approved = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<Product(id={self.id}, name='{self.product_name}')>"
