"""
Celery worker application.

Handles background tasks: email delivery, SMS, push notifications,
webhook processing, scheduled jobs, and async saga steps.

Run the worker:
  uv run celery -A app.worker worker --loglevel=info --concurrency=4

Run the beat scheduler (for periodic tasks):
  uv run celery -A app.worker beat --loglevel=info

Queue design (Milestone 1 — single queue; expand per milestone):
  default      — general background tasks
  email        — email delivery (separate for back-pressure control)
  sms          — SMS delivery
  webhooks     — outbound webhook delivery with retry
  scheduled    — periodic maintenance tasks

Configuration is injected from the application settings so the same
.env file drives both the API server and Celery workers.
"""

from __future__ import annotations

from celery import Celery
from celery.signals import worker_process_init

from app.shared.config.settings import get_settings
from app.shared.logging.logger import setup_logging

settings = get_settings()

celery_app = Celery(
    "sportsos",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        # Task modules are added here as they are implemented per milestone.
        # "app.infrastructure.tasks.email",
        # "app.infrastructure.tasks.sms",
    ],
)

celery_app.conf.update(
    # Serialization — JSON only; never use pickle (security risk).
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    # Timezone
    timezone="UTC",
    enable_utc=True,
    # Task behavior
    task_track_started=True,
    task_acks_late=True,           # Acknowledge after completion, not receipt.
    worker_prefetch_multiplier=1,  # One task at a time per worker process.
    # Result expiry
    result_expires=86_400,         # 24 hours
    # Queue routing
    task_default_queue="default",
    task_queues={
        "default": {"exchange": "default", "routing_key": "default"},
        "email": {"exchange": "email", "routing_key": "email"},
        "sms": {"exchange": "sms", "routing_key": "sms"},
        "webhooks": {"exchange": "webhooks", "routing_key": "webhooks"},
        "scheduled": {"exchange": "scheduled", "routing_key": "scheduled"},
    },
    # Beat schedule (periodic tasks — populated per milestone)
    beat_schedule={},
)


@worker_process_init.connect
def on_worker_process_init(**kwargs: object) -> None:
    """Initialize logging when a Celery worker process starts."""
    setup_logging()
