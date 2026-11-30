
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Price


class PriceRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(
        self,
        ticker: str,
        price: Decimal,
        timestamp: int,
    ) -> Price:
        record = Price(
            ticker=ticker,
            price=price,
            timestamp=timestamp,
        )

        self._session.add(record)
        self._session.flush()

        return record

    def get_all(self, ticker: str) -> list[Price]:
        stmt = (
            select(Price)
            .where(Price.ticker == ticker)
            .order_by(Price.timestamp.asc(), Price.id.asc())
        )

        return list(self._session.scalars(stmt).all())

    def get_latest(self, ticker: str) -> Price | None:
        stmt = (
            select(Price)
            .where(Price.ticker == ticker)
            .order_by(Price.timestamp.desc(), Price.id.desc())
            .limit(1)
        )

        return self._session.scalar(stmt)

    def get_by_date(
        self,
        ticker: str,
        target_date: date,
    ) -> list[Price]:
        start = datetime.combine(
            target_date,
            time.min,
            tzinfo=timezone.utc,
        )

        end = start + timedelta(days=1)

        stmt = (
            select(Price)
            .where(
                Price.ticker == ticker,
                Price.timestamp >= int(start.timestamp()),
                Price.timestamp < int(end.timestamp()),
            )
            .order_by(Price.timestamp.asc(), Price.id.asc())
        )

        return list(self._session.scalars(stmt).all())
