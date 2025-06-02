import logging
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
import datetime

from app.utils.update_db import update_db

log = logging.getLogger('uvicorn')

scheduler = BackgroundScheduler()

async def generate_job():
    log.info("Cron job executed")
    await update_db()
    
    
async def start_scheduler():    
    now = datetime.datetime.now()
    first_run = now.replace(hour=4, minute=0, second=0, microsecond=0)
    if now >= first_run:
        # if we’ve already passed today’s 4 AM, schedule for 4 AM the next day
        first_run += datetime.timedelta(days=1)

    trigger = IntervalTrigger(
        days=1,
        start_date=datetime.datetime.now()
    )
    scheduler.add_job(
        generate_job,
        trigger=trigger,
        id="update_db_every_day",
        replace_existing=True,
    )
    
    scheduler.start()