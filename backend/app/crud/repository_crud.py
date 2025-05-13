from datetime import datetime, time
import logging
from typing import List, Optional
from sqlalchemy import asc, distinct, exists, func, desc
from sqlmodel import select
from fastapi import APIRouter, Query, status
from sqlalchemy.orm import aliased

from app.config import Settings, get_settings
from app.models.sql_models import Dataset, DatasetResponse, FilterDatasetResponse, FilterModelResponse, Model, ModelResponse, OtherTag, PipelineTag, Repository, RepositoryTagLink, RepositoryTaskLink, SortField, SortOrder, Tag, Task

from app.db import db

log = logging.getLogger('uvicorn')

settings: Settings = get_settings()

def get_dataset_query_base():
    return (select(Dataset.repository_id, Dataset.dataset_id, Dataset.author,
                   Repository.downloads, Repository.likes, Repository.created_at).join(Repository).where(Repository.repository_type == "dataset"))

def filter_range(
    query: select,
    field: str,
    min_value: Optional[float] = None,
    max_value: Optional[float] = None
):
    if min_value is not None:
        query = query.where(getattr(Dataset, field) >= min_value)
    if max_value is not None:
        query = query.where(getattr(Dataset, field) <= max_value)
        
    return query

def filter_by_date(
    date_max: Optional[datetime] = None,
    date_min: Optional[datetime] = None
):
    if date_min is not None:
        dt_start = date_min.replace(hour=00, minute=00, second=00, microsecond=000000)
        query = query.where(Repository.created_at >= dt_start)
    if date_max is not None:
        dt_end = date_max.replace(hour=23, minute=59, second=59, microsecond=999999)
        query = query.where(Repository.created_at <= dt_end)
        
    return query


def filter_by_downloads(
    downloads_max: Optional[int] = None,
    downloads_min: Optional[int] = None
):
    if downloads_min is not None:
        query = query.where(Repository.downloads >= downloads_min)
    if downloads_max is not None:
        query = query.where(Repository.downloads <= downloads_max)
        
    return query


def filter_by_likes(
    likes_max: Optional[int] = None,
    likes_min: Optional[int] = None
):
    if likes_min is not None:
        query = query.where(Repository.likes >= likes_min)
    if likes_max is not None:
        query = query.where(Repository.likes <= likes_max)
        
    return query


def filter_by(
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
    for task_name in tasks:
            subq = (
                select(1)
                .select_from(repo_task_link_alias_1)
                .join(task_alias_1, task_alias_1.task_id == repo_task_link_alias_1.task_id)
                .where(
                    repo_task_link_alias_1.repository_id == Repository.repository_id,
                    task_alias_1.name == task_name
                )
            )
            query = query.where(exists(subq))
            
    return query