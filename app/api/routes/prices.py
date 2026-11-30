
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.dependencies import get_price_service
from app.api.schemas import PriceResponse
from app.db.models import Price
from app.services.price_service import PriceService


def validate_ticker(
    ticker: Annotated[str, Query(min_length=1)],
) -> str:
    ticker = ticker.strip().lower()

    if ticker not in ("btc_usd", "eth_usd"):
        raise HTTPException(
            status_code=422,
            detail=f"Unsupported ticker: {ticker}",
        )

    return ticker


def create_price_router() -> APIRouter:
    router = APIRouter(
        prefix="/prices",
        tags=["Prices"],
    )

    @router.get("", response_model=list[PriceResponse])
    def get_all_prices(
        ticker: Annotated[str, Depends(validate_ticker)],
        service: Annotated[PriceService, Depends(get_price_service)],
    ) -> list[Price]:
        return service.get_all_prices(ticker)

    @router.get("/latest", response_model=PriceResponse)
    def get_latest_price(
        ticker: Annotated[str, Depends(validate_ticker)],
        service: Annotated[PriceService, Depends(get_price_service)],
    ) -> Price:
        price = service.get_latest_price(ticker)

        if price is None:
            raise HTTPException(
                status_code=404,
                detail=f"No prices found for {ticker}",
            )

        return price

    @router.get("/by-date", response_model=list[PriceResponse])
    def get_prices_by_date(
        ticker: Annotated[str, Depends(validate_ticker)],
        target_date: Annotated[date, Query(alias="date")],
        service: Annotated[PriceService, Depends(get_price_service)],
    ) -> list[Price]:
        return service.get_prices_by_date(
            ticker=ticker,
            target_date=target_date,
        )

    return router
