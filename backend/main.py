from fastapi import FastAPI

from .database import init_db
from .routers import products, subscriptions


def create_app() -> FastAPI:
    init_db()

    app = FastAPI(
        title="Price Tracker API",
        version="0.1.0",
        description="API для отслеживания цен товаров с интернет-магазинов",
    )

    app.include_router(products.router)
    app.include_router(subscriptions.router)

    return app


app = create_app()


