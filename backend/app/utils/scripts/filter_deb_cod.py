import logging
import uuid
import pandas as pd
import re
import requests
import os

from huggingface_hub import HfApi
from multiprocessing.pool import ThreadPool
from threading import Semaphore
from multiprocessing import cpu_count

from dotenv import load_dotenv
from sqlmodel import col, delete, select

from app.utils.scripts.get_mdls_tasks_readme import get_readme
from app.utils.utils_funcs import get_abstract
from app.models.mdl_staging_models import HFModelRaw
from app.db import db

from app.config import Settings, get_settings

settings: Settings = get_settings()

load_dotenv()

log = logging.getLogger('uvicorn')

semaphore = Semaphore(5)  # Max 5 concurrent API calls
session = requests.Session()

api_token = settings.hf_access_token

# Initialize the Hugging Face API
api = HfApi(token=api_token)

async def is_coding_model(model_id: str) -> bool:
    """True if the model's HF tags include 'code'."""
    try:
        info = api.model_info(model_id)
        tags = info.tags or []
        return any(t.lower() == "code" or t.lower().startswith("code-") for t in tags)
    except Exception:
        return False


async def is_logging_model(model_id: str) -> bool:
    _, readme, _ = get_readme(model_id)
    if not readme:
        return False
    text = readme.lower()
    abstract = get_abstract(model_id)
    if abstract and abstract != -1:
        text += "\n\n" + abstract.lower()

    # exclude patterns from your process_logging_model
    exclude_patterns = [
        r'[A-Za-z]+\s*log(?!g)[A-Za-z]',
        r'\.[A-Za-z]+\s*log[A-Za-z]*',
        r'[\.\-\_\/\(\)]\s*log[A-Za-z]*',
        r'\s*log[A-Za-z]*[\-\_\/\:\(\)]',
        r'\bimport\s+[A-Za-z_][\w]*(?:\s*,\s*[A-Za-z_][\w]*)*\s+logging\b',
        r'no\s+log',
        r'training\s+log',
        r'train\s+log',
        r'testing\s+log',
        r'test\s+log',
    ]
    exclude_regex = re.compile("|".join(exclude_patterns))
    for m in re.finditer(r'\blog\b', text):
        ctx = text[max(0, m.start()-30): m.start()+30]
        if not exclude_regex.search(ctx):
            return True
    return False


async def is_debug_model(model_id: str) -> bool:
    _, readme, _ = get_readme(model_id)
    if not readme:
        return False
    text = readme.lower()
    abstract = get_abstract(model_id)
    if abstract and abstract != -1:
        text += "\n\n" + abstract.lower()

    exclude_patterns = [
        r'[\.\-\_\/\>\<]\s*debug[A-Za-z]*',
        r'\s*debug[A-Za-z]*[\-\_\/\:\>\<]',
        r'debug[`"\']',
        r'[`"\']debug',
    ]
    exclude_regex = re.compile("|".join(exclude_patterns))
    for m in re.finditer(r'\bdebug\b', text):
        ctx = text[max(0, m.start()-1): m.start()+20]
        if not exclude_regex.search(ctx):
            return True
    return False


async def get_mdls(run_id: uuid.UUID):
    q = select(HFModelRaw).where(HFModelRaw.run_id == run_id)
    result = await db.session.execute(q)
    rows = result.scalars().all()
    return rows

async def delete_mdls(to_delete):
    del_query = delete(HFModelRaw).where(HFModelRaw.id.in_(to_delete))
    await db.session.execute(del_query)
    print("Delete completed")
    
async def update_mdls_tasks(row_id, new_tasks):
    query_upd = select(HFModelRaw).where(HFModelRaw.id == row_id)
    res = await db.session.execute(query_upd)
    obj = res.scalar_one_or_none()
    obj.se_task = new_tasks
    

TASK_CHECKERS = {
    "Debugging": is_debug_model,
    "Coding":   is_coding_model,
    "Logging": is_logging_model
}

async def filter_deb_cod(run_id: uuid.UUID):
    rows = await get_mdls(run_id)
    
    to_delete = []
    to_update = []

    for row in rows:
        # split original, normalize
        orig_tasks = [t.strip() for t in row.se_task.split(",")]
        kept = []

        for t in orig_tasks:
            checker = TASK_CHECKERS.get(t)
            if checker:
                if await checker(row.model_id):
                    kept.append(t)
            else:
                # if no checker defined, we keep as-is
                kept.append(t)

        if not kept:
            print(f"{row.model_id} will be deleted")
            to_delete.append(row.id)
        else:
            new_str = ", ".join(kept)
            if new_str != row.se_task:
                print(f"{row.model_id} will be updated")
                to_update.append((row.id, new_str))

    if to_delete:
        await delete_mdls(to_delete)
        
    for row_id, new_tasks in to_update:
        await update_mdls_tasks(row_id, new_tasks)
        
    await db.session.commit()
    log.info("Cleaning complete.")