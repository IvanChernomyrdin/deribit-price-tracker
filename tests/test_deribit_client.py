
import asyncio
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock

import aiohttp
import pytest

from app.clients.deribit_client import DeribitClient


@pytest.fixture
def client_setup():
    session = MagicMock()
    response = MagicMock()

    session.get.return_value.__aenter__.return_value = response

    client = DeribitClient(session)

    return client, session, response


def test_get_index_price_success(client_setup):
    client, session, response = client_setup

    payload = '{"result": {"index_price": 59446.84000001}}'

    async def parse_response(*, loads):
        return loads(payload)

    response.json = AsyncMock(side_effect=parse_response)

    price = asyncio.run(
        client.get_index_price("btc_usd")
    )

    assert price == Decimal("59446.84000001")

    session.get.assert_called_once_with(
        "https://www.deribit.com/api/v2/public/get_index_price",
        params={"index_name": "btc_usd"},
    )

    response.raise_for_status.assert_called_once()


def test_deribit_api_error(client_setup):
    client, _, response = client_setup

    response.json = AsyncMock(
        return_value={
            "error": {
                "code": 10028,
                "message": "too_many_requests",
            }
        }
    )

    with pytest.raises(RuntimeError, match="Deribit API error"):
        asyncio.run(
            client.get_index_price("btc_usd")
        )


@pytest.mark.parametrize(
    "payload",
    [
        None,
        [],
        "invalid",
        {},
        {"result": None},
        {"result": {}},
        {"result": {"index_price": "100"}},
        {"result": {"index_price": 0}},
        {"result": {"index_price": -1}},
        {"result": {"index_price": True}},
        {"result": {"index_price": Decimal("NaN")}},
    ],
)
def test_invalid_response(client_setup, payload):
    client, _, response = client_setup

    response.json = AsyncMock(return_value=payload)

    with pytest.raises(ValueError):
        asyncio.run(
            client.get_index_price("btc_usd")
        )


def test_http_error(client_setup):
    client, _, response = client_setup

    response.raise_for_status.side_effect = (
        aiohttp.ClientResponseError(
            request_info=MagicMock(),
            history=(),
            status=500,
        )
    )

    with pytest.raises(aiohttp.ClientResponseError):
        asyncio.run(
            client.get_index_price("btc_usd")
        )


def test_connection_error(client_setup):
    client, session, _ = client_setup

    session.get.side_effect = (
        aiohttp.ClientConnectionError("Connection failed")
    )

    with pytest.raises(aiohttp.ClientConnectionError):
        asyncio.run(
            client.get_index_price("btc_usd")
        )
