
from collections.abc import Generator

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.repositories.price_repository import PriceRepository
from app.services.price_service import PriceService


def get_session(
    request: Request,
) -> Generator[Session, None, None]:
    database = request.app.state.database

    with database.create_session() as session:
        yield session


def get_price_service(
    session: Session = Depends(get_session),
) -> PriceService:
    repository = PriceRepository(session)

    return PriceService(
        repository=repository,
        session=session,
    )
