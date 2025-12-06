import asyncio
import logging
import os
import sys
from datetime import datetime
from urllib.parse import urlparse

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import select

from backend.database import SessionLocal, init_db
from backend import models
from .ozon import parse_ozon
from .wb import parse_wb
from .ebay import parse_ebay


logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("price-parser")


PARSE_INTERVAL_MINUTES = int(os.getenv("PARSE_INTERVAL_MINUTES", "60"))


async def parse_single_product(session, product: models.Product):
    parsed_url = urlparse(product.url)
    host = parsed_url.netloc.lower()

    if "ozon" in host:
        parsed = await parse_ozon(product.url)
    elif "wildberries" in host or "wb.ru" in host:
        parsed = await parse_wb(product.url)
    elif "ebay" in host:
        parsed = await parse_ebay(product.url)
    else:
        logger.warning("Unknown host for product %s: %s", product.id, host)
        return

    if parsed.price is None:
        logger.info("No price parsed for product %s (%s)", product.id, product.url)
        return

    old_price = product.last_price
    product.last_price = parsed.price
    session.add(
        models.PriceHistory(
            product_id=product.id,
            price=parsed.price,
            checked_at=datetime.utcnow(),
        )
    )
    session.commit()
    logger.info("Updated product %s price: %s -> %s", product.id, old_price, parsed.price)

    # Проверяем подписки
    subscriptions = (
        session.execute(select(models.Subscription).where(models.Subscription.product_id == product.id))
        .scalars()
        .all()
    )
    for sub in subscriptions:
        if parsed.price <= sub.target_price:
            user = session.get(models.User, sub.user_id)
            if user:
                logger.info(
                    "Trigger notification for user %s, product %s: current=%s, target=%s",
                    user.telegram_id,
                    product.id,
                    parsed.price,
                    sub.target_price,
                )
                # Здесь можно интегрировать реальную отправку сообщения в Telegram.


async def parse_all_products():
    session = SessionLocal()
    try:
        products = session.execute(select(models.Product)).scalars().all()
        logger.info("Start parsing %d products", len(products))
        for product in products:
            try:
                await parse_single_product(session, product)
            except Exception as exc:  # noqa: BLE001
                logger.exception("Error parsing product %s: %s", product.id, exc)
        logger.info("Parsing round finished")
    finally:
        session.close()


def start_scheduler():
    init_db()
    scheduler = AsyncIOScheduler()
    scheduler.add_job(parse_all_products, "interval", minutes=PARSE_INTERVAL_MINUTES)
    scheduler.start()
    logger.info("Scheduler started with interval %s minutes", PARSE_INTERVAL_MINUTES)

    loop = asyncio.get_event_loop()
    try:
        loop.run_forever()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Shutting down scheduler...")
        scheduler.shutdown()


def main():
    """
    Точка входа:
    - без аргументов: запускает планировщик (каждые N минут)
    - с флагом --once или env PARSE_ONCE=1: один проход по всем товарам и выход
    """
    init_db()

    parse_once = os.getenv("PARSE_ONCE") == "1" or "--once" in sys.argv
    if parse_once:
        logger.info("Running single parsing round (PARSE_ONCE mode)")
        asyncio.run(parse_all_products())
    else:
        start_scheduler()


if __name__ == "__main__":
    main()


