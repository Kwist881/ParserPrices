from dataclasses import dataclass
from typing import Optional


@dataclass
class ParsedProduct:
    title: Optional[str]
    price: Optional[float]
    available: bool
    image_url: Optional[str] = None


async def parse_ebay(url: str) -> ParsedProduct:
    """
    Заглушка парсера eBay.
    """
    # TODO: реализовать реальный парсинг eBay
    return ParsedProduct(title=None, price=None, available=False)


