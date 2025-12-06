import asyncio
import logging
import os
from typing import Optional

import httpx
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message


logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("price-bot")


BOT_TOKEN = os.getenv("BOT_TOKEN", "")
BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:8000")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


async def api_post(path: str, json: dict, params: Optional[dict] = None):
    async with httpx.AsyncClient(base_url=BACKEND_URL, timeout=10) as client:
        resp = await client.post(path, json=json, params=params)
        resp.raise_for_status()
        return resp.json()


async def api_get(path: str, params: Optional[dict] = None):
    async with httpx.AsyncClient(base_url=BACKEND_URL, timeout=10) as client:
        resp = await client.get(path, params=params)
        resp.raise_for_status()
        return resp.json()


async def api_delete(path: str, params: Optional[dict] = None):
    async with httpx.AsyncClient(base_url=BACKEND_URL, timeout=10) as client:
        resp = await client.delete(path, params=params)
        resp.raise_for_status()


@dp.message(Command("start"))
async def cmd_start(message: Message):
    text = (
        "Привет! Я бот для отслеживания цен.\n\n"
        "/add <URL> <цена> — добавить товар и подписаться\n"
        "/list — показать твои подписки\n"
        "/unsubscribe <id> — отписаться от подписки\n"
    )
    await message.answer(text)


@dp.message(Command("add"))
async def cmd_add(message: Message):
    """
    Формат: /add <url> <target_price>
    """
    parts = message.text.split()
    if len(parts) < 3:
        await message.answer("Использование: /add <URL> <цена>")
        return

    url = parts[1]
    try:
        target_price = float(parts[2].replace(",", "."))
    except ValueError:
        await message.answer("Не получилось распарсить цену. Пример: 59990 или 59990.0")
        return

    # Создаем товар
    try:
        product = await api_post(
            "/products/",
            json={"title": url, "url": url},
        )
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 400:
            # возможно, товар уже есть — найдем его
            products = await api_get("/products/")
            product = next((p for p in products if p["url"] == url), None)
            if product is None:
                await message.answer("Ошибка при создании товара.")
                return
        else:
            logger.exception("Error creating product: %s", exc)
            await message.answer("Произошла ошибка при создании товара.")
            return

    # Создаем подписку
    try:
        sub = await api_post(
            "/subscriptions/",
            json={"product_id": product["id"], "target_price": target_price},
            params={"telegram_id": message.from_user.id},
        )
    except httpx.HTTPError as exc:  # noqa: BLE001
        logger.exception("Error creating subscription: %s", exc)
        await message.answer("Произошла ошибка при создании подписки.")
        return

    await message.answer(
        f"Подписка создана!\nID подписки: {sub['id']}\n"
        f"Товар: {product['title']}\n"
        f"Целевая цена: {target_price}"
    )


@dp.message(Command("list"))
async def cmd_list(message: Message):
    try:
        subs = await api_get("/subscriptions/", params={"telegram_id": message.from_user.id})
    except httpx.HTTPError as exc:  # noqa: BLE001
        logger.exception("Error getting subscriptions: %s", exc)
        await message.answer("Не удалось получить список подписок.")
        return

    if not subs:
        await message.answer("У тебя пока нет подписок.")
        return

    # Получаем список товаров для отображения заголовков
    products = await api_get("/products/")
    products_map = {p["id"]: p for p in products}

    lines = []
    for s in subs:
        p = products_map.get(s["product_id"])
        title = p["title"] if p else f"product #{s['product_id']}"
        lines.append(f"{s['id']}: {title} — целевая цена {s['target_price']}")

    await message.answer("Твои подписки:\n" + "\n".join(lines))


@dp.message(Command("unsubscribe"))
async def cmd_unsubscribe(message: Message):
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer("Использование: /unsubscribe <id подписки>")
        return
    try:
        sub_id = int(parts[1])
    except ValueError:
        await message.answer("ID подписки должен быть числом.")
        return

    try:
        await api_delete(f"/subscriptions/{sub_id}", params={"telegram_id": message.from_user.id})
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 404:
            await message.answer("Подписка не найдена.")
        else:
            logger.exception("Error deleting subscription: %s", exc)
            await message.answer("Ошибка при удалении подписки.")
        return
    except httpx.HTTPError as exc:  # noqa: BLE001
        logger.exception("Error deleting subscription: %s", exc)
        await message.answer("Ошибка при удалении подписки.")
        return

    await message.answer(f"Подписка {sub_id} удалена.")


async def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is not set")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())


