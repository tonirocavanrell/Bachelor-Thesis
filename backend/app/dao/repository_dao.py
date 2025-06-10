from datetime import datetime
import logging
from typing import List, Optional
from sqlalchemy import exists
from sqlmodel import SQLModel, asc, desc, func, select
from sqlalchemy.orm import aliased

from app.config import Settings, get_settings
from app.models.sql_models import Dataset, Model, Repository, RepositoryTagLink, RepositoryTaskLink, RepositoryTypeEnum, SortField, SortOrder, Tag, Task

from app.db import db

log = logging.getLogger('uvicorn')

settings: Settings = get_settings()

def get_dataset_query_base():

    return (select(Dataset.repository_id, Dataset.dataset_id, Dataset.author,
                   Repository.downloads, Repository.likes, Repository.created_at).join(Repository).where(Repository.repository_type == "dataset"))


def get_models_query_base():
    return (select(Model.repository_id, Model.model_id, Model.size,
                   Repository.downloads, Repository.likes, Repository.created_at).join(Repository).where(Repository.repository_type == "model"))


def filter_range(
    query: select,
    field: str,
    min_value: Optional[float] = None,
    max_value: Optional[float] = None
):
    if min_value is not None:
        query = query.where(getattr(Repository, field) >= min_value)
    if max_value is not None:
        query = query.where(getattr(Repository, field) <= max_value)

    return query


def filter_by_date(
    query: select,
    date_min: Optional[datetime] = None,
    date_max: Optional[datetime] = None,
):
    if date_min is not None:
        dt_start = date_min.replace(hour=00, minute=00, second=00, microsecond=000000)
        query = query.where(Repository.created_at >= dt_start)
    if date_max is not None:
        dt_end = date_max.replace(hour=23, minute=59, second=59, microsecond=999999)
        query = query.where(Repository.created_at <= dt_end)

    return query


def add_filter(
    repo_tag_link_alias: Optional[RepositoryTagLink] = None,
    tag_alias: Optional[Tag] = None,
    tag_type: Optional[str] = None,
    tag_category: Optional[str] = None,
    values: Optional[List[str]] = None,
    query: Optional[select] = None,
):
    for value in values:
        subq = (
            select(1)
            .select_from(repo_tag_link_alias)
            .join(tag_alias, tag_alias.id == repo_tag_link_alias.tag_id)
            .where(
                repo_tag_link_alias.repository_id == Repository.repository_id,
                tag_alias.category_name == tag_category,
                tag_alias.value == value,
                tag_alias.tag_type == tag_type
            )
        )
        query = query.where(exists(subq))
        
    return query


def filter_by_tasks(
    tasks: Optional[List[str]] = None,
    query: Optional[select] = None,
):
    repo_task_link_alias_1 = aliased(RepositoryTaskLink)
    task_alias_1 = aliased(Task)
    
    lowered_tasks = [t.strip().lower() for t in tasks]

    for task_name in lowered_tasks:
        subq = (
            select(1)
            .select_from(repo_task_link_alias_1)
            .join(
                task_alias_1,
                task_alias_1.task_id == repo_task_link_alias_1.task_id,
            )
            .where(
                repo_task_link_alias_1.repository_id == Repository.repository_id,
                func.lower(task_alias_1.name) == task_name,
            )
        )
        query = query.where(exists(subq))

    return query


async def get_total_count(
    query: select,
):
    count_query = select(func.count()).select_from(query.subquery())
    result = await db.session.execute(count_query)
    total_count = result.scalar()

    return total_count


def add_sorting(
    query: select,
    sort_field: SortField,
    sort_order: SortOrder,
):
    column = getattr(Repository, sort_field.value)
    query = query.order_by(asc(column) if sort_order == SortOrder.asc else desc(column))

    return query


def add_limit(
    query: select,
    offset: int,
    limit: int
):
    return query.offset(offset).limit(limit)


async def get_rows_from_query(
    query: select
):
    result = await db.session.execute(query)
    rows = result.mappings().all()
    return rows


async def get_task_filters() -> List[tuple[str, str]]:
    query = select(Task.activity, Task.name).distinct()
    result = await db.session.execute(query)
    return result.all()


def get_search_query(
    search_term: str,
    table: SQLModel,
    query: select
):
    if hasattr(table, 'model_id'):
        column = getattr(table, 'model_id')
    elif hasattr(table, 'dataset_id'):
        column = getattr(table, 'dataset_id')
    
    pattern = f"%{search_term}%"
    query = query.where(column.ilike(pattern))
    return query


async def fetch_tasks_links(repo_ids):
    query = (
        select(RepositoryTaskLink.repository_id, Task.name, RepositoryTaskLink.reasoning)
        .join(Task, RepositoryTaskLink.task_id == Task.task_id)
        .where(RepositoryTaskLink.repository_id.in_(repo_ids))
    )
    
    return query


async def fetch_models_repository():
    stmt = select(Repository).where(Repository.repository_type == RepositoryTypeEnum.model)
    result = await db.session.execute(stmt)
    return result.scalars().all()


async def fetch_tag_filters(
    type: RepositoryTypeEnum
):
    stmt = (
        select(
            Tag.category_name,
            Tag.value,
            Tag.label,
        )
        .join(RepositoryTagLink, RepositoryTagLink.tag_id == Tag.id)
        .join(Repository, Repository.repository_id == RepositoryTagLink.repository_id)
        .where(Repository.repository_type == type)
        .distinct()
    )

    result = await db.session.execute(stmt)
    rows = result.all()
    return rows