import asyncio
import uuid
from sqlmodel import select
from sqlmodel import SQLModel
from app.db import db
from app.models.sql_models import (
    Repository,
    Model,
    Tag,
    Task,
    RepositoryTagLink,
    RepositoryTaskLink,
)
from app.models.mdl_staging_models import HFModelStaging

async def get_repo(repository_name):
    query = select(Repository).where(
        Repository.external_id == repository_name,
        Repository.repository_type == "model"
    )
    res = await db.session.execute(query)
    return res.scalars().first()

async def get_model(model_name):
    query = select(Model).where(
        Model.model_id == model_name
    )
    res = await db.session.execute(query)
    return res.scalars().first()

async def get_tag(category, tag_value):
    query = select(Tag).where(
            Tag.tag_type == "model",
            Tag.value == tag_value,
            *( [ Tag.category_name == category ] if category else [] )
        )
    tag_obj = await db.session.execute(query)
    return tag_obj.scalars().first()

async def get_repotag_link(repository_id, tag_id):
    query = select(RepositoryTagLink).where(
        RepositoryTagLink.repository_id == repository_id,
        RepositoryTagLink.tag_id == tag_id
    )
    
    tag_repo_link = await db.session.execute(query)
    return tag_repo_link.scalars().first()

async def get_task(task_name: str):
    task_stmt = select(Task).where(Task.name == task_name)
    task_obj = await db.session.execute(task_stmt)
    return task_obj.scalars().first()

async def get_repotask_link(repository_id, task_id):
    link_stmt = select(RepositoryTaskLink).where(
        RepositoryTaskLink.repository_id == repository_id,
        RepositoryTaskLink.task_id == task_id
    )
    exists = (await db.session.execute(link_stmt)).scalars().first()

async def fill_from_hf_staging(run_id: uuid.UUID):
    stmt = select(HFModelStaging).where(HFModelStaging.run_id == run_id)
    res = await db.session.execute(stmt)
    rows = res.scalars().all()
    
    for row in rows:
        repo = await get_repo(row.model_id)
        if not repo:
            repo = Repository(
                external_id=row.model_id,
                repository_type="model",
                downloads=row.downloads,
                likes=row.likes,
                created_at=row.created_at,
                normalized_likes=row.normalized_likes,
                normalized_downloads=row.normalized_downloads,
                popularity=row.popularity
            )
            db.session.add(repo)
            await db.session.commit()
        
        model = await get_model(row.model_id)
        if not model:
            m = Model(
                repository_id=repo.repository_id,
                model_id=row.model_id,
                size=row.size
            )
            db.session.add(m)
            
        for raw_tag in row.tags:
            if ":" in raw_tag:
                category, value = raw_tag.split(":", 1)
            else:
                category, value = None, raw_tag
                
            tag = await get_tag(category, value)
            if not tag:
                continue
            
            rtag_link = await get_repotag_link(repo.repository_id, tag.id)
            if not rtag_link:
                rtl = RepositoryTagLink(
                    repository_id=repo.repository_id,
                    tag_id=tag.id
                )
                db.session.add(rtl)
                await db.session.commit()
                
        for task_name in row.ml_tasks:
            task = await get_task(task_name)
            if not task:
                continue  # skip unknown tasks
            
            rtask_link = await get_repotask_link(repo.repository_id, task.id)
            if not rtask_link:
                rtskl = RepositoryTaskLink(
                    repository_id=repo.repository_id,
                    task_id=task.task_id
                )
                db.session.add(rtskl)
                await db.session.commit()

    # commit all the inserts/updates
    await db.session.commit()
    print(f"Filled Repository/Model/TagLink/TaskLink for run_id={run_id}")