import asyncio

from parser.ozon import parse_ozon


def test_parse_ozon_stub_returns_structure():
    async def run():
        result = await parse_ozon("https://www.ozon.ru/product/test-1")
        assert hasattr(result, "title")
        assert hasattr(result, "price")
        assert hasattr(result, "available")

    asyncio.run(run())


