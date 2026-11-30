
from celery import Celery

from app.core.config import Settings


def create_celery_app(settings: Settings | None = None) -> Celery:
    if settings is None:
        settings = Settings()

    app = Celery(
        "deribit_price_tracker",
        broker=settings.celery_broker_url,
        include=["app.tasks.price_tasks"],
    )

    app.conf.update(
        timezone="UTC",
        enable_utc=True,
        task_ignore_result=True,
        broker_connection_retry_on_startup=True,
        beat_schedule={
            "collect-index-prices-every-minute": {
                "task": "app.tasks.price_tasks.collect_index_prices",
                "schedule": 60.0,
            },
        },
    )

    return app
