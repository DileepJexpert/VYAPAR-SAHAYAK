"""Celery application configuration."""

from celery import Celery
from celery.schedules import crontab

from src.config import settings

app = Celery("vyapar_sahayak")

app.config_from_object({
    "broker_url": settings.CELERY_BROKER_URL,
    "result_backend": settings.CELERY_RESULT_BACKEND,
    "task_serializer": "json",
    "result_serializer": "json",
    "accept_content": ["json"],
    "timezone": "Asia/Kolkata",
    "task_track_started": True,
    "task_acks_late": True,
    "worker_prefetch_multiplier": 1,
})

app.conf.beat_schedule = {
    "send-daily-summaries": {
        "task": "src.workers.tasks.send_daily_summaries",
        "schedule": crontab(minute="*/5"),
    },
    "reset-daily-message-counts": {
        "task": "src.workers.tasks.reset_daily_message_counts",
        "schedule": crontab(hour=0, minute=0),
    },
    "send-low-stock-alerts": {
        "task": "src.workers.tasks.send_low_stock_alerts",
        "schedule": crontab(hour=8, minute=0),
    },
}

app.autodiscover_tasks(["src.workers"])
