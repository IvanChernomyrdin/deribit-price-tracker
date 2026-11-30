
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI

from app.core.config import Settings
from app.db.database import Database

from app.api.routes.prices import create_price_router



@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = Settings()
    database = Database(settings.database_url)

    app.state.database = database

    try:
        yield
    finally:
        database.dispose()


def create_app() -> FastAPI:
    app = FastAPI(
        title="Deribit Price Tracker",
        description="API для получения индексных цен BTC и ETH",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.include_router(create_price_router())

    @app.get("/health")
    def health_check() -> dict[str, str]:
        return {"status": "ok"}

    return app