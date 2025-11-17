"""
Database Schemas for iris & fantasia

Each Pydantic model represents a collection in MongoDB.
Collection name is the lowercase class name.
"""
from typing import List, Optional
from pydantic import BaseModel, Field, HttpUrl, EmailStr

class Product(BaseModel):
    """Products available in the boutique"""
    title: str = Field(..., description="Product title e.g., Beanie 'Jardin du Luxembourg'")
    slug: str = Field(..., description="URL-friendly unique identifier")
    description: Optional[str] = Field(None, description="Short evocative story/description")
    bullet_points: Optional[List[str]] = Field(default_factory=list)
    care: Optional[str] = Field(None, description="Care instructions")
    price: float = Field(..., ge=0, description="Price in EUR")
    category: str = Field(..., description="bikinis | beanies | mittens")
    images: List[HttpUrl] = Field(default_factory=list, description="High-res image URLs")
    available: bool = Field(True, description="If item can be purchased")
    sold_out: bool = Field(False, description="Mark unique item as sold out")
    unique: bool = Field(True, description="Unique one-off piece")

class OrderItem(BaseModel):
    product_id: str
    title: str
    price: float
    quantity: int = Field(ge=1, default=1)

class Order(BaseModel):
    """Customer orders"""
    customer_name: str
    email: EmailStr
    address_line1: str
    address_line2: Optional[str] = None
    city: str
    postal_code: str
    country: str
    notes: Optional[str] = None
    items: List[OrderItem]
    subtotal: float = Field(ge=0)
    shipping: float = Field(ge=0, default=0)
    total: float = Field(ge=0)
    status: str = Field(default="pending")

class Subscription(BaseModel):
    email: EmailStr
