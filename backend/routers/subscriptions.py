from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db


router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])


def get_or_create_user(db: Session, telegram_id: int) -> models.User:
    user = db.execute(select(models.User).where(models.User.telegram_id == telegram_id)).scalar_one_or_none()
    if user:
        return user
    user = models.User(telegram_id=telegram_id)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/", response_model=schemas.SubscriptionInDB, status_code=status.HTTP_201_CREATED)
def create_subscription(
    telegram_id: int = Query(..., description="Telegram ID пользователя"),
    body: schemas.SubscriptionCreate = None,
    db: Session = Depends(get_db),
):
    if body is None:
        raise HTTPException(status_code=400, detail="Subscription body is required")

    user = get_or_create_user(db, telegram_id=telegram_id)

    product = db.get(models.Product, body.product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    sub = models.Subscription(user_id=user.id, product_id=body.product_id, target_price=body.target_price)
    db.add(sub)
    db.commit()
    db.refresh(sub)
    return sub


@router.get("/", response_model=List[schemas.SubscriptionInDB])
def list_subscriptions(
    telegram_id: int = Query(..., description="Telegram ID пользователя"),
    db: Session = Depends(get_db),
):
    user = db.execute(select(models.User).where(models.User.telegram_id == telegram_id)).scalar_one_or_none()
    if not user:
        return []
    subs = db.execute(select(models.Subscription).where(models.Subscription.user_id == user.id)).scalars().all()
    return subs


@router.delete("/{subscription_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subscription(
    subscription_id: int,
    telegram_id: int = Query(..., description="Telegram ID пользователя"),
    db: Session = Depends(get_db),
):
    user = db.execute(select(models.User).where(models.User.telegram_id == telegram_id)).scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    sub = db.get(models.Subscription, subscription_id)
    if not sub or sub.user_id != user.id:
        raise HTTPException(status_code=404, detail="Subscription not found")
    db.delete(sub)
    db.commit()
    return None


