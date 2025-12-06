from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship, Mapped

from .database import Base


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = Column(Integer, primary_key=True, index=True)
    title: Mapped[str] = Column(Text, nullable=False)
    url: Mapped[str] = Column(Text, nullable=False, unique=True)
    last_price: Mapped[float | None] = Column(Float, nullable=True)
    created_at: Mapped[datetime] = Column(DateTime, default=datetime.utcnow, nullable=False)

    price_history: Mapped[list["PriceHistory"]] = relationship(
        "PriceHistory", back_populates="product", cascade="all, delete-orphan"
    )
    subscriptions: Mapped[list["Subscription"]] = relationship(
        "Subscription", back_populates="product", cascade="all, delete-orphan"
    )


class PriceHistory(Base):
    __tablename__ = "price_history"

    id: Mapped[int] = Column(Integer, primary_key=True, index=True)
    product_id: Mapped[int] = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), index=True)
    price: Mapped[float] = Column(Float, nullable=False)
    checked_at: Mapped[datetime] = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    product: Mapped[Product] = relationship("Product", back_populates="price_history")


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = Column(Integer, primary_key=True, index=True)
    telegram_id: Mapped[int] = Column(Integer, unique=True, index=True, nullable=False)

    subscriptions: Mapped[list["Subscription"]] = relationship(
        "Subscription", back_populates="user", cascade="all, delete-orphan"
    )


class Subscription(Base):
    __tablename__ = "subscriptions"

    id: Mapped[int] = Column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    product_id: Mapped[int] = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), index=True)
    target_price: Mapped[float] = Column(Float, nullable=False)

    user: Mapped[User] = relationship("User", back_populates="subscriptions")
    product: Mapped[Product] = relationship("Product", back_populates="subscriptions")


