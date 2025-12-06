from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, HttpUrl, Field


class PriceHistoryItem(BaseModel):
    id: int
    price: float
    checked_at: datetime

    class Config:
        from_attributes = True


class ProductBase(BaseModel):
    title: str = Field(..., description="Название товара")
    url: HttpUrl


class ProductCreate(ProductBase):
    pass


class ProductInDB(ProductBase):
    id: int
    last_price: Optional[float] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ProductDetail(ProductInDB):
    history: List[PriceHistoryItem] = []


class UserBase(BaseModel):
    telegram_id: int


class UserCreate(UserBase):
    pass


class UserInDB(UserBase):
    id: int

    class Config:
        from_attributes = True


class SubscriptionBase(BaseModel):
    product_id: int
    target_price: float


class SubscriptionCreate(SubscriptionBase):
    pass


class SubscriptionInDB(SubscriptionBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True


