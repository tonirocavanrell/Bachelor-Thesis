import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
import datetime

from app.utils.update_db import insert_new_models, update_metrics

log = logging.getLogger("uvicorn")

scheduler = AsyncIOScheduler()


async def generate_db_job():
    log.info("Daily full-sync job executed")
    await insert_new_models()

async def generate_metrics_job():
    log.info("Half-day metrics sync job executed")
    await update_metrics()


async def start_scheduler():
    now = datetime.datetime.now()
    # # 1) Full‐sync at 4 AM every 24 h
    full_run = now.replace(hour=4, minute=15, second=0, microsecond=0)
    if now >= full_run:
        full_run += datetime.timedelta(days=1)
    scheduler.add_job(
        generate_db_job,
        trigger=IntervalTrigger(days=1, start_date=full_run),
        id="update_db_every_day",
        replace_existing=True,
    )

    # 2) Metrics‐only sync every 12 h, anchored at 3 AM
    metrics_run = now.replace(hour=3, minute=0, second=0, microsecond=0)
    # if past today’s 3 AM, first fire at 3 PM today:
    if now >= metrics_run:
        metrics_run += datetime.timedelta(hours=12)

    freq_trigger = IntervalTrigger(hours=12, start_date=metrics_run)
    scheduler.add_job(
        generate_metrics_job,
        trigger=freq_trigger,
        id="update_metrics_every_12h",
        replace_existing=True,
    )

    scheduler.start()