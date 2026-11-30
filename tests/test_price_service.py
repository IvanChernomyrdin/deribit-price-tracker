
from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest

from app.db.models import Price
from app.repositories.price_repository import PriceRepository
from app.services.price_service import PriceService


@pytest.fixture
def service_setup():
    repository = Mock(spec=PriceRepository)
    session = Mock()

    service = PriceService(
        repository=repository,
        session=session,
    )

    return service, repository, session


def test_save_price_success(service_setup):
    service, repository, session = service_setup

    price = Decimal("60000.50")
    timestamp = 1796032800

    repository.save.return_value = Price(
        id=1,
        ticker="btc_usd",
        price=price,
        timestamp=timestamp,
    )

    result = service.save_price(
        ticker="BTC_USD",
        price=price,
        timestamp=timestamp,
    )

    assert result.price == price

    repository.save.assert_called_once_with(
        ticker="btc_usd",
        price=price,
        timestamp=timestamp,
    )

    session.commit.assert_called_once()


def test_save_invalid_ticker(service_setup):
    service, repository, _ = service_setup

    with pytest.raises(ValueError):
        service.save_price(
            ticker="doge_usd",
            price=Decimal("100"),
            timestamp=1796032800,
        )

    repository.save.assert_not_called()


@pytest.mark.parametrize(
    "price",
    [
        Decimal("0"),
        Decimal("-100"),
        Decimal("NaN"),
        Decimal("Infinity"),
    ],
)
def test_save_invalid_price(service_setup, price):
    service, repository, _ = service_setup

    with pytest.raises(ValueError):
        service.save_price(
            ticker="btc_usd",
            price=price,
            timestamp=1796032800,
        )

    repository.save.assert_not_called()


def test_save_rollback_on_error(service_setup):
    service, repository, session = service_setup

    repository.save.side_effect = RuntimeError(
        "Database error"
    )

    with pytest.raises(RuntimeError):
        service.save_price(
            ticker="btc_usd",
            price=Decimal("60000"),
            timestamp=1796032800,
        )

    session.rollback.assert_called_once()
    session.commit.assert_not_called()


def test_get_all_prices(service_setup):
    service, repository, _ = service_setup

    expected = [
        Price(
            id=1,
            ticker="btc_usd",
            price=Decimal("60000"),
            timestamp=1796032800,
        )
    ]

    repository.get_all.return_value = expected

    result = service.get_all_prices("BTC_USD")

    assert result == expected
    repository.get_all.assert_called_once_with("btc_usd")


def test_get_latest_price(service_setup):
    service, repository, _ = service_setup

    expected = Price(
        id=2,
        ticker="eth_usd",
        price=Decimal("2000"),
        timestamp=1796032800,
    )

    repository.get_latest.return_value = expected

    result = service.get_latest_price("eth_usd")

    assert result == expected
    repository.get_latest.assert_called_once_with("eth_usd")


def test_get_prices_by_date(service_setup):
    service, repository, _ = service_setup

    target_date = date(2026, 11, 30)
    repository.get_by_date.return_value = []

    result = service.get_prices_by_date(
        ticker="btc_usd",
        target_date=target_date,
    )

    assert result == []
    repository.get_by_date.assert_called_once_with(
        ticker="btc_usd",
        target_date=target_date,
    )
