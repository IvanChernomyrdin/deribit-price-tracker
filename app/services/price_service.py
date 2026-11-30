
from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.db.models import Price
from app.repositories.price_repository import PriceRepository


class PriceService:
    def __init__(
        self,
        repository: PriceRepository,
        session: Session,
    ) -> None:
        self._repository = repository
        self._session = session

    @staticmethod
    def _validate_ticker(ticker: str) -> str:
        ticker = ticker.strip().lower()

        if ticker not in ("btc_usd", "eth_usd"):
            raise ValueError(
                f"Unsupported ticker: {ticker}"
            )

        return ticker

    def save_price(
        self,
        ticker: str,
        price: Decimal,
        timestamp: int,
    ) -> Price:
        ticker = self._validate_ticker(ticker)

        if not price.is_finite() or price <= 0:
            raise ValueError("Price must be a positive finite number")

        if timestamp < 0:
            raise ValueError("Timestamp must be non-negative")

        try:
            record = self._repository.save(
                ticker=ticker,
                price=price,
                timestamp=timestamp,
            )

            self._session.commit()
            return record

        except Exception:
            self._session.rollback()
            raise

    def get_all_prices(self, ticker: str) -> list[Price]:
        ticker = self._validate_ticker(ticker)
        return self._repository.get_all(ticker)

    def get_latest_price(self, ticker: str) -> Price | None:
        ticker = self._validate_ticker(ticker)
        return self._repository.get_latest(ticker)

    def get_prices_by_date(
        self,
        ticker: str,
        target_date: date,
    ) -> list[Price]:
        ticker = self._validate_ticker(ticker)

        return self._repository.get_by_date(
            ticker=ticker,
            target_date=target_date,
        )
