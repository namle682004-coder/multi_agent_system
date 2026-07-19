"""Minimal Celery app definition for worker tasks."""

from __future__ import annotations

import os

from celery import Celery


celery_app = Celery(
    "qdrant-workers",
    broker=os.getenv("CELERY_BROKER_URL", "amqp://guest:guest@localhost//"),
    backend=os.getenv("CELERY_RESULT_BACKEND", "rpc://"),
)

celery_app.conf.update(task_track_started=True, task_time_limit=300)
