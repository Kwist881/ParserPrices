from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db


router = APIRouter(prefix="/products", tags=["products"])


@router.post("/", response_model=schemas.ProductInDB, status_code=status.HTTP_201_CREATED)
def create_product(product_in: schemas.ProductCreate, db: Session = Depends(get_db)):
    url_str = str(product_in.url)
    existing = db.execute(select(models.Product).where(models.Product.url == url_str)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=400, detail="Product with this URL already exists")

    product = models.Product(title=product_in.title, url=url_str)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.get("/", response_model=List[schemas.ProductInDB])
def list_products(db: Session = Depends(get_db)):
    products = db.execute(select(models.Product)).scalars().all()
    return products


@router.get("/{product_id}", response_model=schemas.ProductDetail)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(models.Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    history = (
        db.execute(
            select(models.PriceHistory)
            .where(models.PriceHistory.product_id == product_id)
            .order_by(models.PriceHistory.checked_at.desc())
        )
        .scalars()
        .all()
    )

    return schemas.ProductDetail(
        id=product.id,
        title=product.title,
        url=product.url,
        last_price=product.last_price,
        created_at=product.created_at,
        history=history,
    )


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(models.Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    db.delete(product)
    db.commit()
    return None


@router.get("/{product_id}/history", response_model=list[schemas.PriceHistoryItem])
def get_price_history(product_id: int, db: Session = Depends(get_db)):
    product = db.get(models.Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    history = (
        db.execute(
            select(models.PriceHistory)
            .where(models.PriceHistory.product_id == product_id)
            .order_by(models.PriceHistory.checked_at.desc())
        )
        .scalars()
        .all()
    )
    return history


