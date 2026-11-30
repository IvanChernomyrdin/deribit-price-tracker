
import asyncio
import logging

from datetime import datetime, timezone
from decimal import Decimal

import aiohttp

from celery import shared_task

from app.clients.deribit_client import DeribitClient
from app.core.config import Settings
from app.db.database import Database
from app.repositories.price_repository import PriceRepository
from app.services.price_service import PriceService


async def fetch_index_prices() -> dict[str, tuple[Decimal, int]]:
    prices = {}

    timeout = aiohttp.ClientTimeout(total=10)

    async with aiohttp.ClientSession(timeout=timeout) as session:
        client = DeribitClient(session)

        for ticker in ("btc_usd", "eth_usd"):
            try:
                price = await client.get_index_price(ticker)

                timestamp = int(
                    datetime.now(timezone.utc).timestamp()
                )

                prices[ticker] = (price, timestamp)

            except (
                aiohttp.ClientError,
                asyncio.TimeoutError,
                ValueError,
                RuntimeError,
            ):
                logging.getLogger(__name__).exception(
                    "Failed to fetch price for %s",
                    ticker,
                )

    if not prices:
        raise RuntimeError("Failed to fetch any index prices")

    return prices


@shared_task(
    name="app.tasks.price_tasks.collect_index_prices",
    ignore_result=True,
)
def collect_index_prices() -> None:
    prices = asyncio.run(fetch_index_prices())

    settings = Settings()
    database = Database(settings.database_url)

    try:
        with database.create_session() as session:
            repository = PriceRepository(session)
            service = PriceService(repository, session)

            for ticker, (price, timestamp) in prices.items():
                service.save_price(
                    ticker=ticker,
                    price=price,
                    timestamp=timestamp,
                )

                logging.getLogger(__name__).info(
                    "Saved price: %s = %s, timestamp = %s",
                    ticker,
                    price,
                    timestamp,
                )
    finally:
        database.dispose()
