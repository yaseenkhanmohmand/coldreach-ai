from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "cold_email_platform",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    task_routes={
        "app.workers.tasks.send_email_task": {"queue": "emails"},
        "app.workers.tasks.enrich_lead_task": {"queue": "enrichment"},
        "app.workers.tasks.research_prospect_task": {"queue": "enrichment"},
        "app.workers.tasks.process_campaign_step_task": {"queue": "campaigns"},
    },
    task_default_queue="default",
    broker_connection_retry_on_startup=True,
)

celery_app.autodiscover_tasks(["app.workers"])
