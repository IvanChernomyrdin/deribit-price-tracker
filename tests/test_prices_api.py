
from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import get_price_service
from app.db.models import Price
from app.main import create_app
from app.services.price_service import PriceService


@pytest.fixture
def api_setup():
    service = Mock(spec=PriceService)

    app = create_app()
    app.dependency_overrides[get_price_service] = (
        lambda: service
    )

    client = TestClient(app)

    yield client, service

    client.close()
    app.dependency_overrides.clear()


def make_price(
    ticker: str = "btc_usd",
    price: str = "60000.50",
    timestamp: int = 1796032800,
) -> Price:
    return Price(
        id=1,
        ticker=ticker,
        price=Decimal(price),
        timestamp=timestamp,
    )


def test_get_all_prices(api_setup):
    client, service = api_setup

    service.get_all_prices.return_value = [
        make_price(),
    ]

    response = client.get(
        "/prices",
        params={"ticker": "btc_usd"},
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["ticker"] == "btc_usd"
    assert Decimal(data[0]["price"]) == Decimal("60000.50")

    service.get_all_prices.assert_called_once_with(
        "btc_usd"
    )


def test_get_latest_price(api_setup):
    client, service = api_setup

    service.get_latest_price.return_value = make_price()

    response = client.get(
        "/prices/latest",
        params={"ticker": "btc_usd"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["ticker"] == "btc_usd"
    assert Decimal(data["price"]) == Decimal("60000.50")


def test_get_latest_price_not_found(api_setup):
    client, service = api_setup

    service.get_latest_price.return_value = None

    response = client.get(
        "/prices/latest",
        params={"ticker": "btc_usd"},
    )

    assert response.status_code == 404


def test_get_prices_by_date(api_setup):
    client, service = api_setup

    service.get_prices_by_date.return_value = [
        make_price(),
    ]

    response = client.get(
        "/prices/by-date",
        params={
            "ticker": "btc_usd",
            "date": "2026-11-30",
        },
    )

    assert response.status_code == 200
    assert len(response.json()) == 1

    service.get_prices_by_date.assert_called_once_with(
        ticker="btc_usd",
        target_date=date(2026, 11, 30),
    )


@pytest.mark.parametrize(
    "endpoint",
    [
        "/prices",
        "/prices/latest",
        "/prices/by-date?date=2026-11-30",
    ],
)
def test_missing_ticker(api_setup, endpoint):
    client, service = api_setup

    response = client.get(endpoint)

    assert response.status_code == 422


def test_invalid_ticker(api_setup):
    client, service = api_setup

    response = client.get(
        "/prices/latest",
        params={"ticker": "doge_usd"},
    )

    assert response.status_code == 422
    service.get_latest_price.assert_not_called()


def test_invalid_date(api_setup):
    client, service = api_setup

    response = client.get(
        "/prices/by-date",
        params={
            "ticker": "btc_usd",
            "date": "invalid-date",
        },
    )

    assert response.status_code == 422
    service.get_prices_by_date.assert_not_called()


def test_missing_date(api_setup):
    client, service = api_setup

    response = client.get(
        "/prices/by-date",
        params={"ticker": "btc_usd"},
    )

    assert response.status_code == 422


def test_ticker_case_insensitive(api_setup):
    client, service = api_setup

    service.get_all_prices.return_value = []

    response = client.get(
        "/prices",
        params={"ticker": "BTC_USD"},
    )

    assert response.status_code == 200

    service.get_all_prices.assert_called_once_with(
        "btc_usd"
    )
