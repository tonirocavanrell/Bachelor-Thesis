import ast
import datetime
import logging
from typing import List, Optional
import uuid
from sqlmodel import select
from sqlalchemy.exc import SQLAlchemyError

from app.models.mdl_staging_models import HFModelStaging
from app.models.sql_models import Model, Repository, RepositoryTagLink, RepositoryTaskLink, RepositoryTypeEnum, Tag, Task
from app.db import db
from app.config import Settings, get_settings

log = logging.getLogger("uvicorn")
settings: Settings = get_settings()

def parse_tag(raw_tag: str) -> str:
    """
    If raw_tag looks like 'category:value', split it.
    Otherwise, default category_name = 'other' (or something appropriate).
    """
    if ":" in raw_tag:
        category_name, tag_value = raw_tag.split(":", 1)
        # Trim whitespace, if needed
        tag_value = tag_value
    else:
        return None, raw_tag
    return category_name, tag_value

async def upsert_from_staging_row(st: HFModelStaging) -> None:
    """
    Given one HFModelStaging row, create or update:
      - Repository
      - Model (child of Repository)
      - Tags (via parse_tag on each st.tags entry, then RepositoryTagLink)
      - Task  (one row for st.se_task, then RepositoryTaskLink with reasoning)
    """
    # 1) Upsert Repository
    stmt = select(Repository).where(
        Repository.external_id == st.model_id,
        Repository.repository_type == RepositoryTypeEnum.model
    )
    resp = await db.session.execute(stmt)
    repo: Optional[Repository] = resp.scalar_one_or_none()

    if not repo:
        naive_created: Optional[datetime.datetime] = None
        if st.created_at is not None:
            dt0 = st.created_at
            if dt0.tzinfo is not None:
                # move to UTC and drop tzinfo
                dt0 = dt0.astimezone(datetime.timezone.utc).replace(tzinfo=None)
            naive_created = dt0
        repo = Repository(
            external_id = st.model_id,
            repository_type = RepositoryTypeEnum.model,
            downloads = st.downloads,
            likes = st.likes,
            created_at = naive_created,
            normalized_likes = st.normalized_likes,
            normalized_downloads = st.normalized_downloads,
            popularity = st.popularity
        )
        db.session.add(repo)
        await db.session.flush()  # so repo.repository_id is populated
        
    # RepoTagLink
    tag_list = st.tags
    if not tag_list:
        log.info(f"No tags found for model {st.model_id}")
    else:
        parsed_tags = [parse_tag(tag) for tag in tag_list]
        for category_name, tag_value in parsed_tags:                            
            # Look up the corresponding Tag record.
            if not category_name:
                tag_stmt = select(Tag).where(
                    Tag.tag_type == RepositoryTypeEnum.model,
                    Tag.value == tag_value
                )
            else:
                tag_stmt = select(Tag).where(
                    Tag.tag_type == RepositoryTypeEnum.model,
                    Tag.category_name == category_name,
                    Tag.value == tag_value
                )
            tag_obj = await db.session.execute(tag_stmt)
            tag = tag_obj.scalars().first()
            if not tag:
                print(f"Tag '{tag_value}' not found in the database. Skipping it.")
                continue
            
            # Check if the link already exists to avoid duplicates.
            link_stmt = select(RepositoryTagLink).where(
                RepositoryTagLink.repository_id == repo.repository_id,
                RepositoryTagLink.tag_id == tag.id
            )
            link_obj = await db.session.execute(link_stmt)
            existing_link = link_obj.scalars().first()
            if not existing_link:
                # Create and add the link between the repository and the tag.
                link = RepositoryTagLink(
                    repository_id=repo.repository_id,
                    tag_id=tag.id
                )
                db.session.add(link)
        # Commit the changes after processing each repository row.
        await db.session.commit()

    # 2) Upsert Model (child of Repository)
    stmt = select(Model).where(Model.repository_id == repo.repository_id)
    resp = await db.session.execute(stmt)
    mdl: Optional[Model] = resp.scalar_one_or_none()

    if not mdl:
        mdl = Model(
            repository_id = repo.repository_id,
            model_id      = st.model_id,
            size          = st.size
        )
        db.session.add(mdl)
    else:
        mdl.size = st.size

    # 5) Upsert Task (st.se_task: str) into Task table, then link via RepositoryTaskLink
    #    st.se_task is a single string (“Coding”, “Software Design”, etc.)
    stmt = select(Task).where(Task.name == st.se_task)
    resp = await db.session.execute(stmt)
    existing_task: Optional[Task] = resp.scalar_one_or_none()

    if not existing_task:
        existing_task = Task(
            name     = st.se_task,
            activity = st.activity
        )
        db.session.add(existing_task)
        await db.session.flush()

    # Now link RepositoryTaskLink
    stmt = select(RepositoryTaskLink).where(
        RepositoryTaskLink.repository_id == repo.repository_id,
        RepositoryTaskLink.task_id       == existing_task.task_id
    )
    resp = await db.session.execute(stmt)
    rtl: Optional[RepositoryTaskLink] = resp.scalar_one_or_none()

    if not rtl:
        rtl = RepositoryTaskLink(
            repository_id = repo.repository_id,
            task_id       = existing_task.task_id,
            reasoning     = st.reasoning or ""
        )
        db.session.add(rtl)
    try:
        await db.session.commit()
    except SQLAlchemyError as e:
        await db.session.rollback()
        log.error(f"Failed to sync staging→normalized for {st.model_id}: {e}")
        raise


# ─────────── Main ETL: Scan staging and call upsert for each row ───────────

async def sync_staging_to_normalized(run_id: uuid.UUID):
    """
    Reads all HFModelStaging rows for the latest run_id (or all runs), 
    and upserts them into Repository/Model/Tag/Task etc.
    """
    log.info(f"Syncing staging rows for run {run_id} → normalized tables")
    stmt = select(HFModelStaging).where(HFModelStaging.run_id == run_id)
    resp = await db.session.execute(stmt)
    staging_rows: List[HFModelStaging] = resp.scalars().all()

    for st in staging_rows:
        await upsert_from_staging_row(st)

    log.info("Finished syncing staging to normalized schema.")