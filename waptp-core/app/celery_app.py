from celery import Celery
from app.config import settings

celery_app = Celery(
    "waptp",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.modules.xss_scanner", "app.modules.sqli_scanner", "app.tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour max per task
    worker_prefetch_multiplier=1,  # Fair task distribution
)
