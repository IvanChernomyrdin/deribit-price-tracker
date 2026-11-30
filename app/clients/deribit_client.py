
import json
from decimal import Decimal

import aiohttp


class DeribitClient:
    def __init__(
        self,
        session: aiohttp.ClientSession,
        base_url: str = "https://www.deribit.com/api/v2",
    ) -> None:
        self._session = session
        self._base_url = base_url.rstrip("/")

    async def get_index_price(self, ticker: str) -> Decimal:
        url = f"{self._base_url}/public/get_index_price"

        async with self._session.get(
            url,
            params={"index_name": ticker},
        ) as response:
            response.raise_for_status()

            data = await response.json(
                loads=lambda text: json.loads(
                    text,
                    parse_float=Decimal,
                )
            )

        if not isinstance(data, dict):
            raise ValueError("Invalid Deribit response")

        if data.get("error"):
            raise RuntimeError(
                f"Deribit API error: {data['error']}"
            )

        result = data.get("result")

        if not isinstance(result, dict):
            raise ValueError("Invalid Deribit response")

        raw_price = result.get("index_price")

        if (
            isinstance(raw_price, bool)
            or not isinstance(raw_price, (int, Decimal))
        ):
            raise ValueError("Invalid index price")

        price = Decimal(str(raw_price))

        if not price.is_finite() or price <= 0:
            raise ValueError("Invalid index price")

        return price
