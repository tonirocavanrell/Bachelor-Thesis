import datetime
import logging
from pathlib import Path
from sqlalchemy.exc import IntegrityError
from typing import List, Optional
import uuid

from huggingface_hub import HfApi
from sqlmodel import select

from app.db import db
from app.models.mdl_staging_models import HFModelRaw, HFModelStaging
from app.config import get_settings, Settings
from app.utils.scripts.filter_gemini import get_reasoning
from app.utils.utils_funcs import se_activities, se_tasks

log = logging.getLogger("uvicorn")

settings: Settings = get_settings()
hf_api = HfApi(token=settings.hf_access_token)

mapping_pathfile_name = {
    "Requirements engineering": 'RE',
    "Software design": 'SD',
    "Software implementation": 'SI',
    "Software quality assurance": 'SQA',
    "Software maintenance": 'SM'
}
# 2) Build two dicts:
#    - task_to_activity:    lowercase(task) → its activity
#    - task_to_titlecase:   lowercase(task) → original task string
task_to_activity = {}
task_to_titlecase = {}

for activity, tasks_group in zip(se_activities, se_tasks):
    for original_task in tasks_group:
        key = original_task.strip().lower()
        task_to_activity[key] = activity
        task_to_titlecase[key] = original_task.strip()   # preserve exact casing


HERE = Path(__file__).resolve().parent
PROMPTS_DIR: Optional[Path] = None
for ancestor in HERE.parents:
    cand = ancestor / "prompts"
    if cand.is_dir():
        PROMPTS_DIR = cand
        break

if PROMPTS_DIR is None:
    raise FileNotFoundError(f"Could not find a “prompts/” directory above {HERE!r}")

async def populate_staging_from_raw(run_id: uuid.UUID) -> None:
    """
    1) Select all rows from hf_models_raw for this run_id.
    2) For each raw entry, split raw.se_task on commas, lowercase/strip each piece,
       then look up:
         - activity via `task_to_activity`
         - titlecase via `task_to_titlecase`
       and insert one staging row per task, using the correct titlecase string.
    """
    stmt = select(HFModelRaw).where(HFModelRaw.run_id == run_id)
    result = await db.session.execute(stmt)
    raws: List[HFModelRaw] = result.scalars().all()

    for raw in raws:
        model_id = raw.model_id
        raw_task_field = raw.se_task or ""
        # Split on commas, strip whitespace, lowercase everything
        split_tasks = [
            piece.strip().lower()
            for piece in raw_task_field.split(",")
            if piece.strip()
        ]

        # Fetch HF metadata once per model_id
        try:
            info = hf_api.model_info(model_id, token=settings.hf_access_token)
        except Exception as e:
            log.warning(f"Error fetching model_info for {model_id}: {e}")
            continue

        tags: List[str] = info.tags or []
        downloads = getattr(info, "downloads", None)
        likes = getattr(info, "likes", None)
        created_at = None
        iso_ts = None

        if hasattr(info, "created_at") and info.created_at:
            iso_ts = info.created_at
        elif hasattr(info, "createdAt") and info.createdAt:
            iso_ts = info.createdAt

        if iso_ts:
            if isinstance(iso_ts, str):
                created_at = datetime.datetime.fromisoformat(iso_ts.rstrip("Z")) \
                                    .replace(tzinfo=datetime.timezone.utc)
            elif isinstance(iso_ts, datetime.datetime):
                if iso_ts.tzinfo is None:
                    created_at = iso_ts.replace(tzinfo=datetime.timezone.utc)
                else:
                    created_at = iso_ts.astimezone(datetime.timezone.utc)
                    
        storage = None
        if hasattr(info, "usedStorage"):
            storage = info.usedStorage

        arxiv = [t.split("arxiv:")[1] for t in tags if t.startswith("arxiv:")]
        dataset = info.pipeline_tag or []
        region = [t.split("region:")[1] for t in tags if t.startswith("region:")]
        library_name = getattr(info, "library_name", None)

        now = datetime.datetime.now(datetime.timezone.utc)
        days = max((now - created_at).days, 1) if created_at else 1
        normalized_likes = (likes / days) if (likes is not None) else None
        normalized_downloads = (downloads / days) if (downloads is not None) else None
        popularity = ((normalized_likes or 0) + (normalized_downloads or 0))

        # 3) Insert one staging row per normalized task; use titlecase and activity lookups
        for normalized_task in split_tasks:
            activity = task_to_activity.get(normalized_task, "")
            if not activity:
                log.warning(f"Skipping '{normalized_task}' because it has no mapped activity.")
                continue

            se_task_titlecase = task_to_titlecase.get(normalized_task, normalized_task.title())

            activity_filename = mapping_pathfile_name.get(activity)
            if not activity_filename:
                log.warning(f"Skipping '{se_task_titlecase}': activity '{activity}' not in mapping_pathfile_name.")
                continue
            prompt_path = PROMPTS_DIR / activity_filename / f"{activity_filename}_prompt.txt"
            
            if not prompt_path.is_file():
                log.error(f"Prompt file not found at: {prompt_path}")
                continue

            result = await get_reasoning(model_id, prompt_path)
            if result is None:
                continue
            

            reasoning, decision = result
            
            log.info(f"Decision for {model_id} is {decision} because: {reasoning}")
            if decision == "yes":
                staging = HFModelStaging(
                    model_id=model_id,
                    reasoning=reasoning,
                    tags=tags,
                    size=storage,
                    dataset=(dataset if isinstance(dataset, list) else [dataset]),
                    arxiv=arxiv,
                    region=region,
                    downloads=downloads,
                    likes=likes,
                    library_name=library_name,
                    created_at=created_at,
                    normalized_likes=normalized_likes,
                    normalized_downloads=normalized_downloads,
                    popularity=popularity,
                    se_task=se_task_titlecase,
                    activity=activity,
                    similar_models=[],
                    fetched_at=raw.fetched_at,
                    run_id=run_id
                )

                db.session.add(staging)
                try:
                    await db.session.commit()
                except IntegrityError:
                    await db.session.rollback()
                    log.info(
                        f"Staging row already exists for {model_id} / task '{se_task_titlecase}', skipping."
                    )

        log.info(f"Finished populating hf_models_staging for run_id={run_id}")

