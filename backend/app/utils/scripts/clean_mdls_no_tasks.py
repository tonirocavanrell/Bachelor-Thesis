#!/usr/bin/env python3
import logging
import uuid

from sqlmodel import Session, delete
from app.db import db
from app.models.mdl_staging_models import HFModelRaw

# Configure logging
logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

# Any se_task values that mean “no real task found”
PLACEHOLDER_TASKS = [
    "_no_readme_",
    "_no_abstract_",
    "_no_se_tasks_",
]

async def clean_empty_tasks(run_id: uuid.UUID) -> None:
    """
    Remove from hf_models_raw all rows whose se_task is just a placeholder
    """
    stmt = (
        delete(HFModelRaw)
        .where(HFModelRaw.se_task.in_(PLACEHOLDER_TASKS), HFModelRaw.run_id == run_id)
    )
    result = await db.session.execute(stmt)
    deleted = result.rowcount or 0
    await db.session.commit()
    log.info(f"Deleted {deleted} placeholder rows from hf_models_raw")

if __name__ == "__main__":
    clean_empty_tasks()
