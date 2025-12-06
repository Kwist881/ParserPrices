from dataclasses import dataclass
from typing import Optional


@dataclass
class ParsedProduct:
    title: Optional[str]
    price: Optional[float]
    available: bool
    image_url: Optional[str] = None


async def parse_wb(url: str) -> ParsedProduct:
    """
    Заглушка парсера Wildberries.
    """
    # TODO: реализовать реальный парсинг WB
    return ParsedProduct(title=None, price=None, available=False)


