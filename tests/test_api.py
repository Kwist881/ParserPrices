from fastapi.testclient import TestClient

from backend.main import app
from backend.database import init_db


client = TestClient(app)


def setup_module(module):
    init_db()


def test_create_and_get_product():
    resp = client.post(
        "/products/",
        json={"title": "Test Product", "url": "https://example.com/item/1"},
    )
    assert resp.status_code == 201
    data = resp.json()
    product_id = data["id"]

    resp_get = client.get(f"/products/{product_id}")
    assert resp_get.status_code == 200
    data_get = resp_get.json()
    assert data_get["id"] == product_id
    assert data_get["title"] == "Test Product"


def test_subscriptions_flow():
    # Create product
    resp = client.post(
        "/products/",
        json={"title": "Sub Product", "url": "https://example.com/item/2"},
    )
    assert resp.status_code in (201, 400)
    if resp.status_code == 201:
        product_id = resp.json()["id"]
    else:
        # product exists, find it
        products = client.get("/products/").json()
        product_id = next(p["id"] for p in products if p["url"] == "https://example.com/item/2")

    # Create subscription
    resp = client.post(
        "/subscriptions/",
        params={"telegram_id": 12345},
        json={"product_id": product_id, "target_price": 100.0},
    )
    assert resp.status_code == 201
    sub_id = resp.json()["id"]

    # List subscriptions
    resp = client.get("/subscriptions/", params={"telegram_id": 12345})
    assert resp.status_code == 200
    subs = resp.json()
    assert any(s["id"] == sub_id for s in subs)

    # Delete subscription
    resp = client.delete(f"/subscriptions/{sub_id}", params={"telegram_id": 12345})
    assert resp.status_code == 204


