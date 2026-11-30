
import argparse

from app.tasks.celery_app import create_celery_app


def main() -> None:
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "component",
        choices=("worker", "beat"),
    )

    args = parser.parse_args()

    app = create_celery_app()

    if args.component == "worker":
        app.start([
            "worker",
            "--loglevel=INFO",
            "--concurrency=1",
        ])
    else:
        app.start([
            "beat",
            "--loglevel=INFO",
            "--schedule=/tmp/celerybeat-schedule",
        ])


if __name__ == "__main__":
    main()
