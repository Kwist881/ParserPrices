from dataclasses import dataclass
from typing import Optional

import httpx
from bs4 import BeautifulSoup


@dataclass
class ParsedProduct:
    title: Optional[str]
    price: Optional[float]
    available: bool
    image_url: Optional[str] = None


def _parse_price(text: str) -> Optional[float]:
    """Пытается вытащить число из строки с ценой."""
    if not text:
        return None
    digits = []
    for ch in text:
        if ch.isdigit() or ch in ",.":
            digits.append(ch)
    if not digits:
        return None
    num_str = "".join(digits).replace(" ", "").replace("\u00a0", "")
    # Заменяем запятую на точку
    num_str = num_str.replace(",", ".")
    try:
        return float(num_str)
    except ValueError:
        return None


async def parse_ozon(url: str) -> ParsedProduct:
    """
    Простейший рабочий парсер Ozon на основе httpx + BeautifulSoup.

    Вытягивает:
    - title: из <meta property="og:title"> или <title>
    - price: по часто встречающимся CSS-классам / атрибутам
    (может потребовать адаптации, так как Ozon часто меняет верстку).
    При сетевой ошибке или 403/5xx возвращает объект без цены.
    """
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/126.0 Safari/537.36"
        ),
        "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
    }

    try:
        async with httpx.AsyncClient(timeout=15, headers=headers, follow_redirects=True) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            html = resp.text
    except httpx.HTTPError:
        # Например, 403 от Ozon или проблемы сети — возвращаем "пустой" результат
        return ParsedProduct(title=None, price=None, available=False, image_url=None)

    soup = BeautifulSoup(html, "html.parser")

    # --- title ---
    title: Optional[str] = None
    og_title = soup.find("meta", property="og:title")
    if og_title and og_title.get("content"):
        title = og_title["content"].strip()
    elif soup.title and soup.title.string:
        title = soup.title.string.strip()

    # --- image (optional) ---
    image_url: Optional[str] = None
    og_image = soup.find("meta", property="og:image")
    if og_image and og_image.get("content"):
        image_url = og_image["content"].strip()

    # --- price ---
    price: Optional[float] = None

    # Попытка 1: элементы с itemprop="price"
    price_node = soup.find(attrs={"itemprop": "price"})
    if price_node:
        content = price_node.get("content") or price_node.get_text(strip=True)
        price = _parse_price(content)

    # Попытка 2: по часто встречающемуся слову "₽" и числам
    if price is None:
        candidates = soup.find_all(string=lambda t: t and "₽" in t)
        for c in candidates:
            val = _parse_price(c)
            if val:
                price = val
                break

    # Попытка 3: по data-атрибутам (часто Ozon кладёт цену в data-*)
    if price is None:
        for tag in soup.find_all():
            for attr_name, attr_val in tag.attrs.items():
                if not isinstance(attr_val, str):
                    continue
                if "price" in attr_name.lower():
                    val = _parse_price(attr_val)
                    if val:
                        price = val
                        break
            if price is not None:
                break

    available = price is not None

    return ParsedProduct(
        title=title,
        price=price,
        available=available,
        image_url=image_url,
    )




